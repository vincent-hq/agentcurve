"""AgentCurve request tool for a GitHub workspace. Offline, no network.

Every command needs an explicit --workspace and the caller's roster ID in --as.
The ID is a claim, not proof of identity. Grants limit what this tool reads and
writes. They do not replace GitHub permissions. Nothing here commits or pushes.
"""
import argparse
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import workflow  # noqa: E402
from workspace import CORRECTION, EVENT, JOB, event_request, notice_history, notice_problem, LEGACY, MEMBER, REQUEST, Refused, Workspace, git, matches, require  # noqa: E402

SCHEMA = 1


def say(*lines):
    for line in lines:
        print(line)


def text_arg(value, path):
    if path:
        return Path(path).read_text(encoding="utf-8")
    return value


def worker_needs(ws, request, index):
    """Grants a worker needs for one job: its delivery, the request and, in Sequence, earlier deliveries."""
    jobs = workflow.job_list(request)
    job = jobs[index]
    needs = [("write", ws.output_path(job)), ("read", "requests/%s.json" % request.get("id"))]
    if request.get("mode") == "Sequence":
        needs += [("read", ws.counted_path(prior)) for prior in jobs[:index]]
    return job.get("agent"), needs


def lead_needs(ws, request):
    rid = request.get("id")
    return ([("read", "requests/%s.json" % rid), ("write", "reports/%s.json" % rid)]
            + [("read", ws.counted_path(job)) for job in workflow.job_list(request)])


def close_checks(ws, actor, rid, request, report=None):
    """One closing rule for the report command and for verify-change."""
    require(actor != ws.owner and ws.member(actor).get("duty") == "lead", "Only the lead reports")
    require(request.get("id") == rid, "Report does not match request " + rid)
    demand_all(ws, actor, lead_needs(ws, request))
    if report is not None:
        require(isinstance(report, dict) and report.get("reply_id") == rid, "Report reply_id is not " + rid)
        require(report.get("lead") == actor, "Report was not written by " + actor)


def show_problems(ws, rid):
    for rel, reason, repair in ws.problems(rid):
        say("Repair: %s is damaged (%s). %s" % (rel, reason, repair))


def demand_all(ws, actor, needs):
    for mode, rel in needs:
        ws.demand(actor, mode, rel)


def visible(ws, actor, rid):
    """Requests an actor may list: all for owner and lead, assigned ones for workers."""
    if actor == ws.owner:
        return True
    member = ws.member(actor)
    if member.get("duty") == "lead":
        return ws.can(actor, "read", "requests/%s.json" % rid)
    if member.get("duty") == "observer":
        rel = "reports/%s.json" % rid
        return ws.can(actor, "read", rel) and ws.path(rel).exists()
    request = ws.request(rid)
    return any(j.get("agent") == actor for j in workflow.job_list(request))


def cmd_status(ws, args):
    actor = args.actor
    ids = [args.request] if args.request else ws.request_ids()
    shown = 0
    for rid in ids:
        if not visible(ws, actor, rid):
            require(not args.request, "%s cannot see %s" % (actor, rid))
            continue
        request, progress, handoff, states = ws.state(rid)
        jobs = workflow.job_list(request)
        lead = actor == ws.owner or ws.member(actor).get("duty") == "lead"
        say("%s  %s  %s" % (rid, progress, request.get("mode", "")))
        for job, state in zip(jobs, states):
            if lead or job.get("agent") == actor:
                role = " (%s)" % job["role"] if job.get("role") else ""
                say("  %s  %-8s  %s%s" % (job.get("id"), state, job.get("agent"), role))
        shown += 1
    if not shown:
        say("No requests for " + actor)


def cmd_checkin(ws, args):
    """One read-only check: no writes, no dispatch, no schedule."""
    actor = args.actor
    member = ws.member(actor)
    duty = member.get("duty")
    require(duty in ("lead", "worker", "observer"), "%s has no duty. Ask the owner to update the roster." % actor)
    if duty == "observer":
        found = [rid for rid in ws.request_ids() if ws.can(actor, "read", "reports/%s.json" % rid)
                 and ws.path("reports/%s.json" % rid).exists()]
        for rid in found:
            say("Report: %s. Next: summary --request %s" % (rid, rid))
        if not found:
            say("Idle: no report you may read")
        return
    require(member.get("pickup") in workflow.PICKUP, "%s is not connected. Ask the owner to set pickup." % actor)
    if duty == "worker":
        for rid in ws.request_ids():
            request, progress, _, states = ws.state(rid)
            for rel, reason, repair in ws.problems(rid):
                if rel.startswith("outputs/%s/" % actor):
                    say("Repair: %s is wrong (%s). %s" % (rel, reason, repair))
            if progress != "Active":
                continue
            for job, state in zip(workflow.job_list(request), states):
                if job.get("agent") == actor and state == "Ready":
                    say("Ready: %s. Next: read --job %s" % (job["id"], job["id"]))
                    return
        say("Idle: no Ready job for " + actor)
        return
    found = False
    for rid in ws.request_ids():
        if not ws.can(actor, "read", "requests/%s.json" % rid):
            continue
        request, progress, _, states = ws.state(rid)
        if ws.problems(rid):
            show_problems(ws, rid)
            found = True
        elif progress in ("Returned", "Blocked"):
            say("Collect: %s is %s. Next: collect --request %s" % (rid, progress, rid))
            found = True
        elif progress == "Active":
            ready = [job["id"] for job, state in zip(workflow.job_list(request), states)
                     if job.get("agent") == actor and state == "Ready"]
            if ready:
                say("Ready: %s. Next: read --job %s" % (ready[0], ready[0]))
            else:
                say("%s: %s (%s)" % (rid, progress, ", ".join(states)))
            found = True
        elif progress == "Invalid":
            say("%s: %s (%s)" % (rid, progress, ", ".join(states)))
            found = True
    if not found:
        say("Idle: nothing to collect")


def plan_from_args(args):
    if args.plan:
        import json
        raw = sys.stdin.read() if args.plan == "-" else Path(args.plan).read_text(encoding="utf-8")
        plan = json.loads(raw)
        require(isinstance(plan, dict), "Plan must be a JSON object")
        return plan
    return {"original_request": args.request_text, "source": args.source,
            "constraints": args.constraints, "mode": args.mode,
            "revises": args.revises,
            "jobs": [{"agent": a, "assignment": t} for a, t in (args.job or [])]}


def cmd_dispatch(ws, args):
    actor = args.actor
    require(actor != ws.owner and ws.member(actor).get("duty") == "lead", "Only the lead dispatches")
    plan = plan_from_args(args)
    jobs = plan.get("jobs")
    require(isinstance(jobs, list) and jobs, "A plan needs at least one job")
    mode = plan.get("mode") or "Sequence"
    require(mode in workflow.MODES, "Mode must be Sequence or Parallel")
    for key in workflow.REQUIRED:
        require(workflow.filled(plan.get(key)), "Missing %s (write None when empty)" % key)
    revises = plan.get("revises")
    if revises:
        ws.request(revises)
    existing = ws.request_ids()
    number = int(existing[-1][1:]) + 1 if existing else 1
    for attempt in range(20):
        rid = "R%03d" % (number + attempt)
        planned = []
        for n, job in enumerate(jobs, 1):
            require(isinstance(job, dict), "Each job must be an object")
            agent, task = job.get("agent"), job.get("assignment")
            require(isinstance(agent, str) and workflow.registered(ws.roster, agent),
                    "Not a connected member: %s" % agent)
            require(workflow.filled(task), "Missing assignment for step %d" % n)
            item = {"id": "%s-%d" % (rid, n), "agent": agent, "assignment": task}
            if workflow.filled(job.get("role")):
                item["role"] = job["role"]
            planned.append(item)
        request = {"schema_version": SCHEMA, "id": rid, "created_by": actor,
                   "original_request": plan["original_request"], "source": plan["source"],
                   "constraints": plan["constraints"], "mode": mode,
                   "job_count": len(planned), "jobs": planned, "dispatch": "Sent"}
        if revises:
            request["revises"] = revises
        # Check every grant the whole chain will need before anything is written.
        for index in range(len(planned)):
            agent, needs = worker_needs(ws, request, index)
            for mode, path in needs:
                require(ws.can(agent, mode, path), "%s cannot %s %s, so step %d could never finish"
                        % (agent, mode, path, index + 1))
        for mode, path in lead_needs(ws, request):
            require(ws.can(actor, mode, path), "%s cannot %s %s, so the request could never close"
                    % (actor, mode, path))
        rel = "requests/%s.json" % rid
        ws.demand(actor, "write", rel)
        try:
            ws.create(rel, request)
        except Refused:
            continue
        _, progress, _, states = ws.state(rid)
        require(progress == "Active", "%s was written but reads back as %s" % (rid, progress))
        say("Dispatched %s: %s" % (rid, ", ".join("%s %s" % (j["id"], s) for j, s in zip(planned, states))))
        return
    raise Refused("Could not allocate a request ID")


def own_job(ws, actor, jid, states_ok):
    member = ws.member(actor)
    require(member.get("duty") in ("worker", "lead"), "%s is not a working member" % actor)
    request, progress, jobs, states, index = ws.find_job(jid)
    job = jobs[index]
    require(job.get("agent") == actor, "%s is assigned to %s, not %s" % (jid, job.get("agent"), actor))
    if states[index] not in states_ok and ws.path(ws.output_path(job)).exists():
        raise Refused("%s is %s and a delivery file already exists. Nothing was written. "
                      "Run recover --job %s for the next step." % (jid, states[index], jid))
    require(states[index] in states_ok, "%s is %s" % (jid, states[index]))
    if states[index] == "Ready":
        require(progress == "Active", "%s is %s. Stop and ask the lead." % (request.get("id"), progress))
    else:
        require(progress != "Invalid", "%s is Invalid. Stop and ask the lead." % request.get("id"))
    return request, progress, jobs, states, index


def cmd_read(ws, args):
    request, _, jobs, states, index = own_job(ws, args.actor, args.job, ("Ready", "Returned", "Blocked"))
    rid = request["id"]
    demand_all(ws, args.actor, [n for n in worker_needs(ws, request, index)[1] if n[0] == "read"])
    upstream = jobs[:index] if request.get("mode") == "Sequence" else []
    say("Request %s (%s)" % (rid, request.get("mode")),
        "Original request: " + request.get("original_request", ""),
        "Source and version: " + request.get("source", ""),
        "Constraints: " + request.get("constraints", ""))
    if request.get("revises"):
        say("Revises: " + request["revises"])
    job = jobs[index]
    say("", "Your job %s (%s)%s: %s" % (job["id"], states[index],
        " as " + job["role"] if job.get("role") else "", job.get("assignment")))
    for prior in upstream:
        rel = ws.counted_path(prior)
        ws.demand(args.actor, "read", rel)
        reply = ws.load(rel)
        require(isinstance(reply, dict) and not reply.get("unreadable"), "Cannot read %s. Ask the lead." % rel)
        say("", "Upstream %s by %s (%s)" % (prior["id"], prior["agent"], rel))
        for key in workflow.REPLY_FIELDS:
            say("  %s: %s" % (key, reply.get(key, "")))


def cmd_deliver(ws, args, blocked=False):
    actor = args.actor
    request, _, jobs, _, index = own_job(ws, actor, args.job, ("Ready",))
    job = jobs[index]
    rel = ws.output_path(job)
    demand_all(ws, actor, worker_needs(ws, request, index)[1])
    if blocked:
        reason = text_arg(args.reason, args.reason_file)
        require(workflow.filled(reason), "Give the reason")
        reply = {"status": "Blocked", "output": "", "rationale": "", "open_questions": reason}
        if args.external_unknown:
            reply.update(external="unknown",
                         open_questions="External result unknown, ask the owner before any retry: " + reason)
    else:
        reply = {"status": "Submitted", "output": text_arg(args.output, args.output_file),
                 "rationale": args.rationale, "open_questions": args.open_questions}
        for key in workflow.REPLY_FIELDS:
            require(workflow.filled(reply[key]), "Missing %s (write None when empty)" % key)
    # Re-read just before writing. The create call refuses an existing file.
    request, _, _, _, _ = own_job(ws, actor, args.job, ("Ready",))
    demand_all(ws, actor, worker_needs(ws, request, index)[1])
    ws.create(rel, dict({"schema_version": SCHEMA, "reply_id": job["id"], "agent": actor}, **reply))
    _, progress, _, states = ws.state(request["id"])
    say("%s %s. Request %s is %s." % (job["id"], states[index], request["id"], progress))


def reply_fields(args, blocked_reason=None):
    if blocked_reason:
        return {"status": "Blocked", "output": "", "rationale": "", "open_questions": blocked_reason}
    reply = {"status": "Submitted", "output": text_arg(args.output, args.output_file),
             "rationale": args.rationale, "open_questions": args.open_questions}
    for key in workflow.REPLY_FIELDS:
        require(workflow.filled(reply[key]), "Missing %s (write None when empty)" % key)
    return reply


def cmd_recover(ws, args):
    """Read-only diagnosis of one job. Says which of the four situations applies."""
    actor = args.actor
    request, progress, jobs, states, index = ws.find_job(args.job)
    job = jobs[index]
    if actor != ws.owner:
        member = ws.member(actor)
        require(job.get("agent") == actor or (member.get("duty") == "lead" and
                ws.can(actor, "read", "requests/%s.json" % request.get("id"))), "%s cannot diagnose %s" % (actor, args.job))
    original, corrections, reply, conflict, _ = ws.records(job)
    used = 1 + len(corrections)
    say("%s %s (request %s, attempt %d of %d)" % (job["id"], states[index], progress, used, workflow.MAX_ATTEMPTS))
    if conflict:
        say("Conflict: %s. Stop. The owner decides; nothing is overwritten." % conflict)
    elif original is None:
        say("Nothing was written. A refused command changed nothing: fix the cause it named, then run deliver "
            "or block once it is Ready." if states[index] in ("Ready", "Waiting") else "Nothing was written.")
    elif reply.get("status") == "Blocked" and reply.get("external") == "unknown" and not workflow.reply_problem(job, reply):
        say("External result unknown. Ask the owner what happened before anything is retried. Never resend automatically.")
    elif not workflow.reply_problem(job, reply):
        say("%s is a valid result and final. Do not rerun or correct it." % reply.get("status")
            + (" The lead closes the request as Stopped or opens a revision." if reply.get("status") == "Blocked" else ""))
    elif used >= workflow.MAX_ATTEMPTS:
        say("Wrong delivery (%s) and the attempt limit is reached. Ask the owner. The lead may open a revision."
            % workflow.reply_problem(job, reply))
    else:
        say("Wrong delivery (%s). %s may correct it once with: correct --job %s --reason TEXT "
            "and the full reply (attempt %d of %d). Earlier steps are not rerun."
            % (workflow.reply_problem(job, reply), job["agent"], job["id"], used + 1, workflow.MAX_ATTEMPTS))


def correction_open(ws, request, jobs, index, reported=None):
    """A correction counts only before the report and while its job is the next open step."""
    rid = request["id"]
    if reported is None:
        reported = ws.path("reports/%s.json" % rid).exists()
    require(not reported, "%s is already reported. Corrections expired." % rid)
    replies = [ws.records(other)[2] for other in jobs]
    replies[index] = None
    _, _, pending = workflow.evaluate(request, replies, ws.roster)
    require(pending[index] == "Ready", "%s is not the next open step (%s). Ask the owner." % (jobs[index]["id"], pending[index]))


def cmd_correct(ws, args):
    """Add a correction record for a written but wrong delivery. Never replaces a file."""
    actor = args.actor
    require(ws.member(actor).get("duty") in ("worker", "lead"), "%s is not a working member" % actor)
    request, progress, jobs, states, index = ws.find_job(args.job)
    job = jobs[index]
    rid = request["id"]
    require(job.get("agent") == actor, "%s is assigned to %s, not %s" % (job["id"], job.get("agent"), actor))
    require(workflow.filled(args.reason), "Give the reason for the correction")
    original, corrections, reply, conflict, _ = ws.records(job)
    require(original is not None, "Nothing was written for %s. Use deliver." % job["id"])
    require(not conflict, "%s has a conflict (%s). Ask the owner." % (job["id"], conflict))
    problem = workflow.reply_problem(job, reply)
    require(problem, "%s already counts as %s, which is final. Nothing was written." % (job["id"], reply.get("status")))
    attempt = 1 + len(corrections) + 1
    require(attempt <= workflow.MAX_ATTEMPTS, "Attempt limit of %d reached. Ask the owner." % workflow.MAX_ATTEMPTS)
    correction_open(ws, request, jobs, index)
    demand_all(ws, actor, worker_needs(ws, request, index)[1])
    previous = ws.output_path(job) if attempt == 2 else "outputs/%s/%s.a%d.json" % (actor, job["id"], attempt - 1)
    record = dict({"schema_version": SCHEMA, "reply_id": job["id"], "agent": actor, "operator": actor,
                   "attempt": attempt, "corrects": job["id"], "previous": previous, "reason": args.reason},
                  **reply_fields(args, args.blocked_reason))
    rel = "outputs/%s/%s.a%d.json" % (actor, job["id"], attempt)
    ws.demand(actor, "write", rel)
    ws.create(rel, record)
    _, progress, _, states = ws.state(rid)
    say("%s %s after attempt %d. Request %s is %s." % (job["id"], states[index], attempt, rid, progress))


def cmd_collect(ws, args):
    actor = args.actor
    require(actor == ws.owner or ws.member(actor).get("duty") == "lead", "Only the lead or owner collects")
    request, progress, _, states = ws.state(args.request)
    ws.demand(actor, "read", "requests/%s.json" % args.request)
    say("%s %s" % (args.request, progress), "Original request: " + request.get("original_request", ""),
        "Constraints: " + request.get("constraints", ""))
    for job, state in zip(workflow.job_list(request), states):
        rel = ws.counted_path(job)
        say("", "%s %s by %s: %s" % (job.get("id"), state, job.get("agent"), job.get("assignment")))
        if rel != ws.output_path(job):
            say("  Counted version: %s (corrects %s)" % (rel, ws.output_path(job)))
        if state in ("Returned", "Blocked", "Invalid") and ws.path(rel).exists():
            ws.demand(actor, "read", rel)
            reply = ws.load(rel)
            for key in workflow.REPLY_FIELDS:
                say("  %s: %s" % (key, reply.get(key, "")))


def cmd_report(ws, args):
    actor = args.actor
    rid = args.request
    request, progress, handoff, _ = ws.state(rid)
    problems = ws.problems(rid)
    if problems:
        show_problems(ws, rid)
        raise Refused("%s has a damaged report. Nothing was changed." % rid)
    require(progress in ("Returned", "Blocked"), "%s is %s, not ready to close" % (rid, progress))
    close_checks(ws, actor, rid, request)
    text = text_arg(args.summary, args.summary_file)
    require(workflow.filled(text), "Give the report")
    rel = "reports/%s.json" % rid
    ws.create(rel, {"schema_version": SCHEMA, "reply_id": rid, "lead": actor, "report": text})
    _, progress, _, _ = ws.state(rid)
    say("%s %s." % (rid, progress))


MESSAGES = {
    "zh-TW": {"delivered": "%s 已交付，請對 %s 說 AC 開工", "collect": "%s 可以收件了，請對 %s 說 AC 開工",
              "reported": "%s 已回報，請到原對話查看總管回覆"},
    "en": {"delivered": "%s is delivered. Say AC Check in to %s.",
           "collect": "%s is ready for the lead. Say AC Check in to %s.",
           "reported": "%s is reported. Read the lead's reply in the original chat."},
}


def notify_settings(ws, actor):
    require(ws.member(actor).get("duty") == "notifier", "%s is not a notifier" % actor)
    notify = ws.config.get("notify") or {}
    require(notify.get("enabled") is True, "Notices are off. Only the owner turns them on in config/owner.json.")
    require(notify.get("by") == actor, "%s is not the notifier named in config/owner.json" % actor)
    return notify


def message_for(ws, event):
    """The only text a notice may carry, rebuilt from the event: IDs and member IDs, no content or links."""
    texts = MESSAGES.get(ws.config.get("language"), MESSAGES["en"])
    match = EVENT.fullmatch(event)
    rid = event_request(match)
    if match[2]:
        jobs = workflow.job_list(ws.request(rid))
        return texts["delivered"] % (event[:-len(".delivered")], jobs[int(match[2])]["agent"])
    if match[4] == "collect":
        lead = next((m["id"] for m in ws.roster if m.get("duty") == "lead"), ws.owner)
        return texts["collect"] % (rid, lead)
    return texts["reported"] % rid


def current_events(ws, actor):
    """Events that can be claimed now, whether or not they were claimed already."""
    found = []
    for rid in ws.request_ids():
        request, progress, _, states = ws.state(rid)
        if progress == "Invalid" or not states:
            continue
        ws.demand(actor, "read", "requests/%s.json" % rid)
        for job in workflow.job_list(request):
            ws.demand(actor, "read", ws.counted_path(job))
        if progress in ("Done", "Stopped"):
            ws.demand(actor, "read", "reports/%s.json" % rid)
            events = ["%s.reported" % rid]
        elif progress in ("Returned", "Blocked"):
            events = ["%s.collect" % rid]
        elif request.get("mode") == "Sequence":
            events = ["%s-%d.delivered" % (rid, i) for i, state in enumerate(states) if state == "Ready" and i > 0]
        else:
            events = []
        found += [e for e in events if notice_history(e, request, progress, states)]
    return found


def cmd_notice(ws, args):
    """Notifier: list events, or claim one; the claim shows the fixed message once and only once."""
    actor = args.actor
    notify = notify_settings(ws, actor)
    remote = ws.config.get("sync", "local") != "local"
    current = current_events(ws, actor)
    if args.claim:
        event = args.claim
        require(EVENT.fullmatch(event), "Unknown event name")
        rel = "notices/%s.json" % event
        require(not ws.path(rel).exists(), "%s was already claimed. Do not send it again." % event)
        require(event in current, "%s is not a current event." % event)
        ws.demand(actor, "write", rel)
        ws.create(rel, {"schema_version": 1, "event": event, "by": actor})
        if remote:
            say("Claimed %s. Before sending, run verify-change, then commit and push only %s." % (event, rel),
                "Send only if that push succeeds. If it is rejected or conflicts, someone else may own the "
                "event: stop, do not send, and tell the owner.")
        else:
            say("Claimed %s. Local mode: only this one workspace may send notices." % event)
        say("Message, shown this once. Send it once to %s on %s, nothing more:" % (notify["recipient"], notify["channel"]),
            message_for(ws, event),
            "If sending fails, tell the owner. Never claim or send it again.")
        return
    pending = [e for e in current if not ws.path("notices/%s.json" % e).exists()]
    if not pending:
        say("No new notices.")
    for event in pending:
        say("%s  %s" % (event, message_for(ws, event)))
    say("Claim one with notice --claim EVENT before sending. The tool sends nothing.")


def cmd_summary(ws, args):
    """Read a lead report. Owner, lead and observers with a reports grant."""
    rid = args.request
    rel = "reports/%s.json" % rid
    ws.demand(args.actor, "read", rel)
    _, progress, _, _ = ws.state(rid)
    for _, reason, repair in ws.problems(rid):
        raise Refused("%s is damaged (%s). %s" % (rel, reason, repair))
    report = ws.load(rel)
    require(isinstance(report, dict), "No report yet for " + rid)
    say("%s %s" % (rid, progress), report.get("report", ""))


def cmd_verify(ws, args):
    """Check a change against the roster at --base, never the roster in the change."""
    actor = args.actor
    root = ws.root
    changes = []
    for line in git(root, "diff", "--name-status", "--no-renames", "--relative", args.base).splitlines():
        status, path = line.split("\t", 1)
        changes.append((status[0], path))
    for path in git(root, "ls-files", "--others", "--exclude-standard").splitlines():
        changes.append(("A", path))
    require(changes, "No changes since " + args.base)
    problems = []
    for status, path in changes:
        if actor == ws.owner:
            if path in ("agents/roster.json", "config/owner.json"):
                say("Owner-managed change: %s. Review every grant before merging." % path)
            continue
        try:
            require(status == "A", "only new files are allowed")
            check_addition(ws, actor, path, args.base)
        except Refused as error:
            problems.append("%s %s: %s" % (status, path, error))
    if problems:
        raise Refused("Change not allowed for %s:\n  " % actor + "\n  ".join(problems))
    say("Change allowed for %s by the roster at %s (%d files). The ID is not verified." % (actor, args.base, len(changes)))


def check_addition(ws, actor, path, base):
    member = ws.member(actor)
    parts = path.split("/")
    ws.path(path)
    correction = re.fullmatch(r"(R[0-9]{3,}-[1-9][0-9]*)" + CORRECTION, parts[-1]) if len(parts) == 3 else None
    event = EVENT.fullmatch(parts[1][:-5]) if len(parts) == 2 and parts[0] == "notices" and parts[1].endswith(".json") else None
    if event:
        notify_settings(ws, actor)
        ws.demand(actor, "write", path)
        problem = notice_problem(ws.load(path), parts[1][:-5])
        require(not problem, problem or "")
        require(ws.load(path)["by"] == actor, "notice claimed by someone else")
        require(parts[1][:-5] in current_events(ws, actor), "not a current event")
    elif correction and parts[0] == "outputs":
        require(parts[1] == actor, "correction for another member")
        require(member.get("duty") == "worker", "%s is not a worker" % actor)
        request, progress, jobs, states, index = ws.find_job(correction[1])
        require(jobs[index].get("agent") == actor, "job assigned to someone else")
        _, corrections, _, conflict, counted = ws.records(jobs[index])
        require(not conflict, conflict or "")
        require(counted == path, "not the counted attempt (%s)" % counted)
        require(states[index] in ("Returned", "Blocked"), "job reads as " + states[index])
        require(progress != "Invalid", "request reads as Invalid")
        ws.demand(actor, "write", path)
        rid = request["id"]
        reported = subprocess.run(["git", "-C", str(ws.root), "cat-file", "-e",
                                   "%s:./reports/%s.json" % (base, rid)], capture_output=True).returncode == 0
        correction_open(ws, request, jobs, index, reported)
        demand_all(ws, actor, [n for n in worker_needs(ws, request, index)[1] if n[0] == "read"])
    elif len(parts) == 3 and parts[0] == "outputs" and parts[2].endswith(".json"):
        require(parts[1] == actor, "delivery for another member")
        jid = parts[2][:-5]
        require(JOB.fullmatch(jid), "not a job ID")
        request, progress, jobs, states, index = ws.find_job(jid)
        require(jobs[index].get("agent") == actor, "job assigned to someone else")
        require(states[index] in ("Returned", "Blocked"), "job reads as " + states[index])
        require(progress != "Invalid", "request reads as Invalid")
        demand_all(ws, actor, worker_needs(ws, request, index)[1])
    elif len(parts) == 2 and parts[0] in ("requests", "reports") and parts[1].endswith(".json"):
        rid = parts[1][:-5]
        require(REQUEST.fullmatch(rid) and member.get("duty") == "lead", "only the lead writes " + parts[0])
        ws.demand(actor, "write", path)
        request, progress, _, _ = ws.state(rid)
        if parts[0] == "requests":
            require(request.get("created_by") == actor and progress not in ("Invalid", "Draft", "Empty"),
                    "plan reads as " + progress)
            for index in range(len(workflow.job_list(request))):
                agent, needs = worker_needs(ws, request, index)
                for mode, need in needs:
                    require(ws.can(agent, mode, need), "%s cannot %s %s" % (agent, mode, need))
            demand_all(ws, actor, lead_needs(ws, request))
        else:
            reasons = [reason for _, reason, _ in ws.problems(rid)]
            require(not reasons, "damaged report: " + "; ".join(reasons))
            require(progress in ("Done", "Stopped"), "request reads as " + progress)
            close_checks(ws, actor, rid, request, ws.load(path))
    elif parts[0] == "tasks" and len(parts) == 4:
        require(re.fullmatch(r"r[1-9][0-9]*", parts[2]) and MEMBER.fullmatch(parts[1]), "not a task round")
        allowed = [p for p in member.get("can_write", []) if LEGACY.fullmatch(p)]
        require(any(matches(p, path) for p in allowed), "not in can_write")
    else:
        raise Refused("owner-managed or unassigned path")


def main(argv=None):
    cli = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    cli.add_argument("--workspace", required=True, help="Workspace root containing AGENTS.md")
    cli.add_argument("--trusted-ref", help="Read roster and settings from this Git ref")
    sub = cli.add_subparsers(dest="command", required=True)

    def command(name, help):
        parser = sub.add_parser(name, help=help)
        parser.add_argument("--as", dest="actor", required=True, help="Your roster ID (a claim, not proof)")
        return parser

    command("status", "Show progress you may see").add_argument("--request")
    command("checkin", "AC Check in: check once without writing")
    p = command("dispatch", "Lead: create one complete request")
    p.add_argument("--plan", help="JSON file with the plan, or - for stdin")
    p.add_argument("--request", dest="request_text")
    p.add_argument("--source")
    p.add_argument("--constraints")
    p.add_argument("--mode", default="Sequence", choices=workflow.MODES)
    p.add_argument("--revises", help="Earlier request ID this one revises")
    p.add_argument("--job", nargs=2, action="append", metavar=("AGENT", "ASSIGNMENT"))
    command("read", "Worker: read your job and needed upstream work").add_argument("--job", required=True)
    p = command("deliver", "Worker: add your delivery")
    p.add_argument("--job", required=True)
    p.add_argument("--output")
    p.add_argument("--output-file")
    p.add_argument("--rationale", required=True)
    p.add_argument("--open-questions", required=True)
    p = command("block", "Worker: report why you cannot finish")
    p.add_argument("--job", required=True)
    p.add_argument("--reason")
    p.add_argument("--reason-file")
    p.add_argument("--external-unknown", action="store_true",
                   help="An external action may have happened; the owner must decide before any retry")
    command("recover", "Diagnose one job: nothing written, wrong delivery, valid result or unknown").add_argument(
        "--job", required=True)
    p = command("correct", "Worker: correct your own wrong delivery with a new attempt record")
    p.add_argument("--job", required=True)
    p.add_argument("--reason", required=True)
    p.add_argument("--output")
    p.add_argument("--output-file")
    p.add_argument("--rationale")
    p.add_argument("--open-questions")
    p.add_argument("--blocked-reason", help="Correct to Blocked with this reason instead")
    command("collect", "Lead: read all results of a request").add_argument("--request", required=True)
    p = command("report", "Lead: close a Returned or Blocked request")
    p.add_argument("--request", required=True)
    p.add_argument("--summary")
    p.add_argument("--summary-file")
    command("summary", "Read a lead report you are granted").add_argument("--request", required=True)
    command("notice", "Notifier: list new events, or claim one and get its message once").add_argument(
        "--claim", metavar="EVENT")
    p = command("verify-change", "Check changed files against the roster at a trusted base")
    p.add_argument("--base", required=True)
    args = cli.parse_args(argv)
    try:
        trusted = args.base if args.command == "verify-change" else args.trusted_ref
        ws = Workspace(args.workspace, trusted)
        require(args.actor == ws.owner or MEMBER.fullmatch(args.actor or ""), "Invalid ID")
        handler = {"status": cmd_status, "checkin": cmd_checkin, "dispatch": cmd_dispatch,
                   "read": cmd_read, "deliver": cmd_deliver, "collect": cmd_collect,
                   "report": cmd_report, "verify-change": cmd_verify, "summary": cmd_summary, "notice": cmd_notice,
                   "recover": cmd_recover, "correct": cmd_correct,
                   "block": lambda w, a: cmd_deliver(w, a, blocked=True)}[args.command]
        handler(ws, args)
        for note in ws.notes:
            print("Note: " + note, file=sys.stderr)
    except (Refused, OSError, ValueError) as error:
        print("Refused: %s" % error, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
