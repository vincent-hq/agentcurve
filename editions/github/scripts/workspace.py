"""Load an explicit AgentCurve workspace and apply the roster's read and write grants.

Grants only constrain what goes through these tools. They do not authenticate the
caller and cannot stop anyone with repository access from editing files directly.
"""
import json
import os
import re
import subprocess
import tempfile
from fnmatch import fnmatchcase
from pathlib import Path

import workflow

MEMBER = re.compile(r"[a-z][a-z0-9-]*")
REQUEST = re.compile(r"R[0-9]{3,}")
JOB = re.compile(r"(R[0-9]{3,})-([1-9][0-9]*)")
ARTIFACT = r"[a-z0-9][a-z0-9-]*\.(?:md|html|txt)"
LEGACY = re.compile(r"tasks/\*/r\*/(" + ARTIFACT + ")")
SEGMENT = re.compile(r"[A-Za-z0-9*?._-]+")
DUTIES = ("lead", "worker", "observer", "notifier")
PICKUPS = ("", "Manual", "Scheduled")
DATA = ("requests", "outputs", "reports", "tasks", "notices")
# Notice events: R001-1.delivered (Sequence step done, next one Ready), R001.collect (every step
# answered, lead to collect) and R001.reported (the lead closed it).
EVENT = re.compile(r"(R[0-9]{3,})-([1-9][0-9]*)\.delivered|(R[0-9]{3,})\.(collect|reported)")
NOTICE_KEYS = {"schema_version", "event", "by"}


def event_request(match):
    return match[1] or match[3]


def notice_history(event, request, progress, states):
    """Whether an event really happened, judged from the request as it stands now."""
    match = EVENT.fullmatch(event)
    if not match or not isinstance(request, dict) or progress == "Invalid":
        return False
    if match[2]:
        index = int(match[2]) - 1
        return (request.get("mode") == "Sequence" and index + 1 < len(states)
                and states[index] == "Returned")
    if match[4] == "collect":
        # A Sequence block leaves later steps Waiting; the request still waits for the lead.
        return progress in ("Returned", "Blocked", "Done", "Stopped")
    return progress in ("Done", "Stopped")


def notice_problem(notice, event):
    if not isinstance(notice, dict) or set(notice) != NOTICE_KEYS:
        return "a notice record holds exactly schema_version, event and by"
    if notice.get("schema_version") != 1 or notice.get("event") != event:
        return "notice record does not match its name"
    if not (isinstance(notice.get("by"), str) and MEMBER.fullmatch(notice["by"])):
        return "notice record names no member"
    return None
TRUSTED = ("agents/roster.json", "config/owner.json")


REPAIR = ("Keep the deliveries as they are and do not redo any job. The owner reviews %s, "
          "keeps a copy outside the workspace or relies on Git history, removes the file in its own commit, "
          "then the lead runs report again.")


def parse(path):
    """Read an existing JSON file. Never returns None, so a file is never mistaken for a missing one."""
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, UnicodeDecodeError, OSError):
        return {"unreadable": True, "damaged": "not readable as UTF-8 JSON"}
    if data is None:
        return {"unreadable": True, "damaged": "JSON null"}
    if not isinstance(data, dict):
        return {"unreadable": True, "damaged": "not a JSON object"}
    return data


def report_problem(report, rid):
    """Why an existing report file cannot close the request, or None when it is valid."""
    if not isinstance(report, dict):
        return "not a JSON object"
    if report.get("unreadable"):
        return report.get("damaged", "not readable as UTF-8 JSON")
    missing = [k for k in ("reply_id", "report") if not workflow.filled(report.get(k))]
    if missing:
        return "missing " + " and ".join(missing)
    if report["reply_id"] != rid:
        return "reply_id %s does not match %s" % (report["reply_id"], rid)
    return None


# The only accepted spelling of a correction: <job>.a2.json, <job>.a3.json ... (no leading zeros).
CORRECTION = r"\.a([2-9]|[1-9][0-9]+)\.json"


def correction_files(folder, jid):
    """([(attempt, file name)], [other names starting with '<job>.a']) inside one member folder."""
    good, odd = [], []
    if folder.is_dir():
        for path in sorted(folder.iterdir()):
            if not path.name.startswith(jid + ".a"):
                continue
            match = re.fullmatch(re.escape(jid) + CORRECTION, path.name)
            if match and path.is_file() and not path.is_symlink():
                good.append((int(match[1]), path.name))
            else:
                odd.append(path.name)
    return good, odd


class Refused(ValueError):
    """An operation the protocol or the roster does not allow."""


def require(condition, message):
    if not condition:
        raise Refused(message)


def matches(pattern, path):
    """Match one path segment at a time, so * never crosses a folder."""
    left, right = pattern.split("/"), path.split("/")
    return len(left) == len(right) and all(fnmatchcase(b, a) for a, b in zip(left, right))


def valid_pattern(pattern):
    parts = pattern.split("/") if isinstance(pattern, str) else []
    return (len(parts) >= 2 and parts[0] in DATA
            and all(SEGMENT.fullmatch(p) and p not in (".", "..") for p in parts))


def validate_notify(config, roster):
    """The owner's optional notify block: off by default, one channel, one recipient, one notifier."""
    notify = config.get("notify")
    if notify is None:
        return
    require(isinstance(notify, dict) and isinstance(notify.get("enabled"), bool), "notify needs enabled true or false")
    if not notify["enabled"]:
        return
    for key in ("channel", "recipient"):
        value = notify.get(key)
        require(isinstance(value, str) and 0 < len(value.strip()) <= 80 and "://" not in value
                and "\n" not in value, "notify %s must be a short name, not a link" % key)
    by = notify.get("by")
    require(any(m.get("id") == by and m.get("duty") == "notifier" for m in roster if isinstance(m, dict)),
            "notify by must name a member with duty notifier")


def validate_roster(roster, owner):
    """Raise ValueError for an unsafe roster. Members without duty use the legacy relay rules."""
    require(isinstance(roster, list) and roster, "Missing roster")
    ids, outputs, leads = {owner}, set(), 0
    for member in roster:
        require(isinstance(member, dict), "Invalid member")
        actor = member.get("id")
        require(isinstance(actor, str) and MEMBER.fullmatch(actor) and actor not in ids,
                "Invalid or duplicate member id")
        ids.add(actor)
        duty = member.get("duty")
        writes = member.get("can_write", [])
        reads = member.get("can_read", [])
        require(isinstance(writes, list) and isinstance(reads, list), "Grants must be lists")
        if duty is None:
            require(member.get("role") and writes, "Missing role or output paths")
        else:
            require(duty in DUTIES, "Unknown duty for " + actor)
            require(member.get("pickup", "") in PICKUPS, "Pickup must be Manual, Scheduled or blank")
            require(member.get("role") is None or isinstance(member.get("role"), str),
                    "Role must be text")
            leads += duty == "lead"
        require(duty != "observer" or not writes, "Observers are read-only: " + actor)
        for path in writes:
            legacy = isinstance(path, str) and LEGACY.fullmatch(path)
            if isinstance(path, str) and path.startswith("tasks/"):
                require(duty in (None, "worker"), "Only workers write task rounds: " + actor)
                require(legacy and legacy[1] not in {"brief.md", "review.md"} | outputs,
                        "Invalid, reserved or overlapping output")
                outputs.add(legacy[1])
            elif duty == "worker":
                require(valid_pattern(path) and path.startswith("outputs/%s/" % actor)
                        and path.count("/") == 2 and path.endswith(".json"),
                        "Workers may only write their own outputs: " + actor)
            elif duty == "notifier":
                require(path == "notices/*.json", "Notifiers may only write notices/*.json: " + actor)
            elif duty == "lead":
                own_output = (valid_pattern(path) and path.startswith("outputs/%s/" % actor)
                              and path.count("/") == 2 and path.endswith(".json"))
                lead_doc = (valid_pattern(path) and path.split("/")[0] in ("requests", "reports")
                            and path.count("/") == 1 and path.endswith(".json"))
                require(lead_doc or own_output,
                        "Leads may only write requests, reports and their own outputs: " + actor)
            else:
                require(False, "Invalid write grant for " + actor)
        for path in reads:
            require(valid_pattern(path), "Invalid read grant for " + actor)
    require(leads <= 1, "Only one lead is allowed")


def git(root, *args):
    result = subprocess.run(["git", "-C", str(root)] + list(args), capture_output=True, text=True)
    if result.returncode:
        raise Refused("git %s failed: %s" % (args[0], result.stderr.strip()))
    return result.stdout


def is_git(root):
    result = subprocess.run(["git", "-C", str(root), "rev-parse", "--is-inside-work-tree"],
                            capture_output=True, text=True)
    return not result.returncode and result.stdout.strip() == "true"


class Workspace:
    def __init__(self, root, trusted_ref=None):
        self.root = Path(root).absolute()
        require((self.root / "AGENTS.md").is_file() and (self.root / "agents/roster.json").is_file(),
                "Not an AgentCurve workspace: " + str(root))
        self.notes = []
        if trusted_ref:
            text = lambda name: git(self.root, "show", "%s:./%s" % (trusted_ref, name))
            self.notes.append("Roster and settings read from " + trusted_ref)
        else:
            if is_git(self.root):
                changed = git(self.root, "status", "--porcelain", "--", *TRUSTED).strip()
                require(not changed, "Uncommitted roster or settings change. The owner must "
                        "review and commit it before tools rely on it.")
            else:
                self.notes.append("Not a Git repository: roster changes cannot be traced")
            text = lambda name: self.path(name).read_text(encoding="utf-8")
        try:
            self.config = json.loads(text("config/owner.json"))
            self.roster = json.loads(text("agents/roster.json"))
        except json.JSONDecodeError as error:
            raise Refused("Unreadable roster or settings: %s" % error)
        require(isinstance(self.config, dict) and workflow.filled(self.config.get("owner")),
                "Owner missing from config/owner.json")
        self.owner = self.config["owner"]
        validate_roster(self.roster, self.owner)
        validate_notify(self.config, self.roster)

    # Paths -----------------------------------------------------------------
    def path(self, rel):
        """Resolve a workspace path, refusing escapes and symbolic links."""
        parts = rel.split("/")
        require(rel and not rel.startswith("/") and all(p not in ("", ".", "..") for p in parts),
                "Unsafe path: " + rel)
        current = self.root
        for part in parts:
            current = current / part
            require(not current.is_symlink(), "Symbolic link refused: " + rel)
        resolved = current.resolve()
        require(self.root.resolve() in resolved.parents, "Path escapes workspace: " + rel)
        return current

    def load(self, rel):
        path = self.path(rel)
        if not path.exists() and not path.is_symlink():
            return None
        return parse(path)

    def create(self, rel, data):
        """Write a new file atomically. Never overwrites."""
        path = self.path(rel)
        path.parent.mkdir(parents=True, exist_ok=True)
        self.path(rel)  # recheck after creating folders
        # mkstemp creates a new, unpredictable file exclusively and never follows a link.
        handle, name = tempfile.mkstemp(dir=str(path.parent), prefix="." + path.name + ".", suffix=".tmp")
        temp = Path(name)
        with os.fdopen(handle, "w", encoding="utf-8") as stream:
            stream.write(json.dumps(data, ensure_ascii=False, indent=2) + "\n")
        try:
            os.link(temp, path)
        except FileExistsError:
            raise Refused("Already exists, not overwritten: " + rel)
        finally:
            temp.unlink()

    # Members and grants ----------------------------------------------------
    def member(self, actor):
        found = [m for m in self.roster if m.get("id") == actor]
        require(len(found) == 1, "Not on the roster: %s" % actor)
        return found[0]

    def can(self, actor, mode, rel):
        if actor == self.owner:
            return mode == "read"
        member = self.member(actor)
        return any(matches(p, rel) for p in member.get("can_" + mode, []))

    def demand(self, actor, mode, rel):
        require(self.can(actor, mode, rel), "%s has no %s grant for %s" % (actor, mode, rel))

    # Protocol data ---------------------------------------------------------
    def request_ids(self):
        folder = self.path("requests")
        if not folder.is_dir():
            return []
        found = [p.stem for p in folder.glob("R*.json") if REQUEST.fullmatch(p.stem)]
        return sorted(found, key=lambda rid: int(rid[1:]))

    def request(self, rid):
        require(REQUEST.fullmatch(rid or ""), "Invalid request ID: %s" % rid)
        data = self.load("requests/%s.json" % rid)
        require(data is not None, "No such request: " + rid)
        return data if isinstance(data, dict) else {"unreadable": True}

    @staticmethod
    def output_path(job):
        return "outputs/%s/%s.json" % (job.get("agent"), job.get("id"))

    def records(self, job):
        """(original, [(attempt, correction)], counted reply, conflict, counted path) for one job.

        The counted path is the real file name that was read, never a rebuilt one.
        """
        agent, jid = job.get("agent"), job.get("id")
        if not (isinstance(agent, str) and MEMBER.fullmatch(agent) and isinstance(jid, str) and JOB.fullmatch(jid)):
            return None, [], None, None, None
        original_path = self.output_path(job)
        original = self.load(original_path)
        good, odd = correction_files(self.path("outputs/" + agent), jid)
        names = dict(good)
        corrections = [(n, self.load("outputs/%s/%s" % (agent, name))) for n, name in good]
        reply, conflict = workflow.resolve(job, original, corrections)
        if odd:
            reply, conflict = workflow.REJECTED, "non-canonical correction file %s (only %s.a2.json, %s.a3.json)" % (
                ", ".join(odd), jid, jid)
        if isinstance(reply, dict) and reply.get("agent") not in (None, agent):
            reply = dict(reply, reply_id=None)
        counted = original_path
        if corrections and not conflict:
            counted = "outputs/%s/%s" % (agent, names[max(names)])
        return original, corrections, reply, conflict, counted

    def counted_path(self, job):
        """The real file whose content counts for a job."""
        return self.records(job)[4] or self.output_path(job)

    def state(self, rid):
        request = self.request(rid)
        if request.get("id") != rid or request.get("unreadable"):
            return request, "Invalid", "", []
        replies = [self.records(job)[2] for job in workflow.job_list(request)]
        report = self.load("reports/%s.json" % rid)
        progress, handoff, states = workflow.evaluate(request, replies, self.roster, report)
        if report is not None and report_problem(report, rid):
            # A report file that exists but cannot close the request is not "waiting to collect".
            progress = "Invalid"
        return request, progress, handoff, states

    def problems(self, rid):
        """Files that exist but are damaged: (path, reason, safe repair). The tools never change them."""
        found = []
        rel = "reports/%s.json" % rid
        report = self.load(rel)
        reason = report_problem(report, rid) if report is not None else None
        if reason:
            found.append((rel, reason, REPAIR % rel))
        try:
            request = self.request(rid)
        except Refused:
            return found
        for job in workflow.job_list(request):
            agent, jid = job.get("agent"), job.get("id")
            if not (isinstance(agent, str) and MEMBER.fullmatch(agent) and isinstance(jid, str) and JOB.fullmatch(jid)):
                continue
            original, corrections, reply, conflict, rel = self.records(job)
            reason = conflict or (workflow.reply_problem(job, reply) if reply is not None else None)
            if reason:
                found.append((rel, reason, "Do not overwrite it or redo finished steps. %s runs "
                              "recover --job %s for the next step." % (agent, jid)))
        return found

    def find_job(self, jid):
        match = JOB.fullmatch(jid or "")
        require(match, "Invalid job ID: %s" % jid)
        request, progress, handoff, states = self.state(match[1])
        index = int(match[2]) - 1
        jobs = workflow.job_list(request)
        require(index < len(jobs) and jobs[index].get("id") == jid, "No such job: " + jid)
        return request, progress, jobs, states, index
