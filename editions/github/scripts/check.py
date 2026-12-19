"""Offline consistency checks. No network, writes, or identity verification."""
import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import workflow  # noqa: E402
from workspace import EVENT, JOB, event_request, notice_history, notice_problem, REPAIR, REQUEST, correction_files, parse, report_problem, validate_notify, validate_roster  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
ID = r"[a-z][a-z0-9-]*"
ARTIFACT = r"[a-z0-9][a-z0-9-]*\.(?:md|html|txt)"
LINK = re.compile(r"\]\(([^)\s]+)\)")
PROTOCOL_DIRS = ("requests", "outputs", "reports", "notices")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def check_protocol(root, roster, public):
    """Every request, delivery and report must belong together and read as a valid state."""
    def load(path):
        data = parse(path)
        require(not data.get("unreadable"), "%s is damaged (%s)" % (path.relative_to(root).as_posix(),
                                                                    data.get("damaged")))
        return data

    requests, expected, verdicts = {}, set(), []
    for name in PROTOCOL_DIRS:
        folder = root / name
        if not folder.exists():
            continue
        require(folder.is_dir() and not folder.is_symlink(), "Invalid folder " + name)
        for path in folder.rglob("*"):
            rel = str(path.relative_to(root))
            require(not path.is_symlink(), "Unexpected symlink " + rel)
            if path.is_dir() or rel == name + "/README.md":
                continue
            require(not public, "Remove request data from public template")
    folder = root / "requests"
    for path in sorted(folder.glob("*")) if folder.is_dir() else []:
        if path.name == "README.md":
            continue
        require(path.suffix == ".json" and REQUEST.fullmatch(path.stem), "Invalid request file " + path.name)
        request = load(path)
        require(request.get("id") == path.stem, "Request ID does not match " + path.name)
        requests[path.stem] = request
    for rid, request in requests.items():
        replies = []
        for job in workflow.job_list(request):
            agent, jid = str(job.get("agent")), str(job.get("id"))
            rel = "outputs/%s/%s.json" % (agent, jid)
            target = root / rel
            expected.add(rel)
            reply = load(target) if re.fullmatch(ID, agent) and target.is_file() else None
            corrections = []
            folder = root / "outputs" / agent
            if re.fullmatch(ID, agent) and JOB.fullmatch(jid):
                good, odd = correction_files(folder, jid)
                require(not odd, "%s: non-canonical correction file %s (only %s.a2.json, %s.a3.json). "
                        "Stop and ask the owner." % (jid, ", ".join(odd), jid, jid))
                for n, name in good:
                    expected.add("outputs/%s/%s" % (agent, name))
                    corrections.append((n, load(folder / name)))
            reply, conflict = workflow.resolve(job, reply, corrections)
            require(not conflict, "%s: %s. Stop and ask the owner." % (jid, conflict))
            if reply is not None and reply.get("agent") not in (None, job.get("agent")):
                reply = dict(reply, reply_id=None)
            replies.append(reply)
        report_path = root / "reports" / (rid + ".json")
        report = None
        if report_path.is_file():
            report = parse(report_path)
            reason = report_problem(report, rid)
            require(not reason, "reports/%s.json is damaged (%s). %s" % (rid, reason, REPAIR % ("reports/%s.json" % rid)))
        verdicts.append((rid,) + workflow.evaluate(request, replies, roster, report))
    for path in (root / "outputs").rglob("*.json") if (root / "outputs").is_dir() else []:
        rel = path.relative_to(root).as_posix()
        require(rel in expected, "Delivery without a matching job: " + rel)
    for path in (root / "reports").glob("*") if (root / "reports").is_dir() else []:
        require(path.name == "README.md" or (path.suffix == ".json" and path.stem in requests),
                "Report without a matching request: " + path.name)
    progress_of = {rid: (progress, states) for rid, progress, _, states in verdicts}
    for path in (root / "notices").glob("*") if (root / "notices").is_dir() else []:
        if path.name == "README.md":
            continue
        name = path.name[:-5] if path.suffix == ".json" else ""
        event = EVENT.fullmatch(name)
        require(event and event_request(event) in requests, "Notice without a matching request: " + path.name)
        notice = parse(path)
        problem = notice_problem(notice, name)
        require(not problem, "notices/%s: %s" % (path.name, problem))
        require(any(m.get("id") == notice["by"] and m.get("duty") == "notifier" for m in roster),
                "notices/%s: claimed by %s, who is not a notifier" % (path.name, notice["by"]))
        rid = event_request(event)
        require(notice_history(name, requests[rid], *progress_of[rid]),
                "notices/%s: no such event happened. Stop and ask the owner." % path.name)
    for rid, progress, _, states in verdicts:
        require(progress not in ("Invalid", "Empty"),
                "%s is %s (jobs: %s). Stop and ask the owner." % (rid, progress, ", ".join(states)))


def check(root, public=False):
    root = root.resolve()

    def read(name):
        return (root / name).read_text(encoding="utf-8")

    config = json.loads(read("config/owner.json"))
    require(isinstance(config, dict) and all(
        isinstance(config.get(k), str) and config[k].strip()
        for k in ("owner", "timezone", "language", "sync")
    ), "Incomplete owner configuration")
    roster = json.loads(read("agents/roster.json"))
    validate_roster(roster, config["owner"])
    validate_notify(config, roster)
    example = root / "examples/team/roster.json"
    if example.is_file():
        validate_roster(json.loads(example.read_text(encoding="utf-8")), config["owner"])
    check_protocol(root, roster, public)

    for item in (root / "tasks").iterdir():
        if item.name == "README.md":
            continue
        require(not public, "Remove task data from public template")
        require(item.is_dir() and re.fullmatch(ID, item.name), "Invalid task id")
        for folder in item.iterdir():
            require(re.fullmatch(r"r[1-9][0-9]*", folder.name)
                    and (folder / "brief.md").is_file(), "Expected rN/brief.md")
            for file in folder.iterdir():
                require(file.is_file() and re.fullmatch(ARTIFACT, file.name)
                        and file.read_text(encoding="utf-8").strip(),
                        "Invalid or empty task file")

    for name in ("AGENTS.md", "SETUP.md", "README.md", "README.zh-TW.md",
                 "USER.md", "pm/priorities.md", "knowledge/feedback.md",
                 "examples/first-relay/brief.md", "examples/vibe-coder/brief.md"):
        require(read(name).strip(), f"Missing content in {name}")
    for directory in (root, root / "docs", root / "templates", root / "requests", root / "outputs",
                      root / "reports", root / "notices", root / "prompts"):
        if not directory.is_dir():
            continue
        docs = directory.glob("*.md") if directory == root else directory.rglob("*.md")
        for doc in docs:
            for target in LINK.findall(doc.read_text(encoding="utf-8")):
                if target.startswith(("https://", "http://", "#", "mailto:")):
                    continue
                dest = (doc.parent / target.split("#")[0]).resolve()
                require(root in dest.parents and dest.exists(), f"Broken link in {doc.name}")

    if public:
        for path in root.rglob("*"):
            rel = path.relative_to(root)
            if rel.parts[0] == ".git":
                continue
            require(not path.is_symlink(), "Unexpected symlink")
            if path.is_dir():
                continue
            require(path.suffix in {".md", ".json", ".py", ".yml"}
                    or str(rel) in {"LICENSE", ".gitignore"}, "Unexpected file type")
            if rel.parts[0] in {"examples", "decisions", "pm", "knowledge", "agents", "config",
                                "requests", "outputs", "reports", "notices", "protocol"}:
                require(rel.as_posix() in {"examples/first-relay/brief.md", "examples/vibe-coder/brief.md",
                        "examples/team/roster.json", "examples/team/plan.json",
                        "decisions/README.md", "pm/priorities.md", "knowledge/feedback.md",
                        "agents/roster.json", "config/owner.json", "protocol/cases.json",
                        "requests/README.md", "outputs/README.md", "reports/README.md",
                        "notices/README.md"},
                        "Unexpected workspace file")
            data = read(rel)
            require(not re.search(r"-----BEGIN [A-Z ]*PRIVATE KEY-----|github_pat_[\w]{20,}|ghp_\w{30,}|/Users/[\w.-]+/", data),
                    "Possible credential or local path")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--public", action="store_true", help="Check a clean release copy")
    try:
        check(ROOT, cli.parse_args().public)
    except (ValueError, OSError) as error:  # Refused is a ValueError
        cli.exit(1, f"Check failed: {error}\n")
    print("Checks passed")
