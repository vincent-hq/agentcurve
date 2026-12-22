"""Derive AgentCurve request and job states from stored facts.

Mirrors the Drive formulas in editions/drive/tools/workflow.mjs. Progress is
computed from the plan, the deliveries and the lead report, so nobody edits a
shared status field. The same cases in protocol/cases.json run on both editions.
"""

MODES = ("Sequence", "Parallel")
PICKUP = ("Manual", "Scheduled")
REQUIRED = ("original_request", "source", "constraints")
REPLY_FIELDS = ("output", "rationale", "open_questions")


def filled(value):
    return isinstance(value, str) and value.strip() != ""


def registered(team, agent):
    """A working member (worker or lead) appears once and has connected (Manual or Scheduled)."""
    matches = [m for m in team if isinstance(m, dict) and m.get("id") == agent]
    return (filled(agent) and len(matches) == 1 and matches[0].get("duty") in ("worker", "lead")
            and matches[0].get("pickup") in PICKUP)


def job_list(request):
    jobs = request.get("jobs")
    return [j if isinstance(j, dict) else {} for j in jobs] if isinstance(jobs, list) else []


def plan_valid(request):
    count = request.get("job_count")
    jobs = job_list(request)
    return (request.get("dispatch") == "Sent"
            and all(filled(request.get(k)) for k in REQUIRED)
            and request.get("mode") in MODES
            and isinstance(count, int) and not isinstance(count, bool) and count > 0
            and isinstance(request.get("jobs"), list) and len(jobs) == count
            and all(j.get("id") == "%s-%d" % (request.get("id"), n) for n, j in enumerate(jobs, 1)))


def reply_check(job, reply, team):
    """Validate one job on its own, like Jobs K in Drive."""
    if not filled(job.get("assignment")) or not registered(team, job.get("agent")):
        return "Invalid"
    if reply is None:
        return "Pending"
    if not isinstance(reply, dict):
        return "Invalid"
    own = reply.get("reply_id") == job.get("id")
    status = reply.get("status")
    if own and status == "Submitted" and all(filled(reply.get(k)) for k in REPLY_FIELDS):
        return "Returned"
    if own and status == "Blocked" and filled(reply.get("open_questions")):
        return "Blocked"
    return "Invalid"


def evaluate(request, replies, team, report=None):
    """Return (progress, handoff, job states). replies align with the plan's jobs."""
    jobs = job_list(request)
    replies = list(replies) + [None] * (len(jobs) - len(replies))
    valid = plan_valid(request)
    checks = [reply_check(job, reply, team) for job, reply in zip(jobs, replies)]
    states = []
    for index, check in enumerate(checks):
        if check == "Invalid":
            states.append("Invalid")
            continue
        ready = valid and (request.get("mode") == "Parallel"
                           or all(c == "Returned" for c in checks[:index]))
        if ready:
            states.append("Ready" if check == "Pending" else check)
        else:
            states.append("Waiting" if check == "Pending" else "Invalid")

    handoff = ""
    if valid:
        if "Invalid" in states:
            handoff = "Invalid"
        elif "Ready" in states:
            handoff = "Active"
        elif "Blocked" in states:
            handoff = "Blocked"
        elif states.count("Returned") == request["job_count"]:
            handoff = "Returned"
        else:
            handoff = "Invalid"

    if not filled(request.get("dispatch")):
        inputs = [request.get(k) for k in REQUIRED + ("mode",)]
        progress = "Draft" if any(filled(v) for v in inputs) or jobs else "Empty"
    elif not valid:
        progress = "Invalid"
    else:
        report = report if isinstance(report, dict) else {}
        reply_id, text = report.get("reply_id"), report.get("report")
        if not filled(reply_id) and not filled(text):
            progress = handoff
        elif reply_id == request.get("id") and filled(text):
            progress = {"Returned": "Done", "Blocked": "Stopped"}.get(handoff, "Invalid")
        else:
            progress = "Invalid"
    return progress, handoff, states


# Corrections ---------------------------------------------------------------
# Only a written but wrong delivery may be corrected. A Returned or Blocked
# delivery is final. Each correction is a new record that names the job it
# corrects, the reason and its attempt number, so the original stays as it was.

MAX_ATTEMPTS = 3  # the original delivery plus two corrections
REJECTED = {"reply_id": None, "status": "Invalid"}


def reply_problem(job, reply):
    """Plain reason a written delivery is wrong, or None when it is a valid result."""
    if not isinstance(reply, dict):
        return "not a JSON object"
    if reply.get("unreadable"):
        return reply.get("damaged", "not readable as UTF-8 JSON")
    if reply.get("agent") not in (None, job.get("agent")):
        return "written for %s" % reply.get("agent")
    if reply.get("reply_id") != job.get("id"):
        return "reply_id %s is not %s" % (reply.get("reply_id"), job.get("id"))
    status = reply.get("status")
    if status == "Submitted":
        missing = [k for k in REPLY_FIELDS if not filled(reply.get(k))]
        return "missing " + ", ".join(missing) if missing else None
    if status == "Blocked":
        return None if filled(reply.get("open_questions")) else "Blocked without a reason"
    return "status must be Submitted or Blocked"


def resolve(job, original, corrections):
    """Pick the reply that counts for a job: (reply, conflict or None).

    corrections is a list of (attempt number, record). Conflicts make the job Invalid:
    a correction without a wrong original, a correction after a valid attempt, gaps or
    repeated numbers, more than MAX_ATTEMPTS, another member's record or a missing reason.
    """
    if not corrections:
        return original, None
    if original is None:
        return REJECTED, "correction without an original delivery"
    if reply_problem(job, original) is None:
        return REJECTED, "a valid delivery is never corrected"
    numbers = [n for n, _ in corrections]
    if sorted(numbers) != list(range(2, 2 + len(numbers))):
        return REJECTED, "attempts must run a2, a3 without gaps or repeats"
    if max(numbers) > MAX_ATTEMPTS:
        return REJECTED, "more than %d attempts" % MAX_ATTEMPTS
    ordered = [record for _, record in sorted(corrections, key=lambda item: item[0])]
    for n, record in enumerate(ordered, 2):
        if not isinstance(record, dict) or record.get("unreadable"):
            return REJECTED, "attempt %d is not readable" % n
        if record.get("agent") != job.get("agent") or record.get("operator", record.get("agent")) != job.get("agent"):
            return REJECTED, "attempt %d is not by %s" % (n, job.get("agent"))
        if record.get("attempt") != n or record.get("corrects") != job.get("id") or not filled(record.get("reason")):
            return REJECTED, "attempt %d lacks attempt, corrects or reason" % n
        if n < len(ordered) + 1 and reply_problem(job, record) is None:
            return REJECTED, "attempt %d was already valid" % n
    return ordered[-1], None
