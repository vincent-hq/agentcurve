# Agent Collaboration Protocol

**English** · [繁體中文](README.zh-TW.md)

The Agent Collaboration Protocol describes what a handoff means, not where it is stored. The Drive edition keeps it in a Google Sheet and the GitHub edition in a private repository. Each edition manages its own version, tools, wake-up schedule and data location. The current Drive formulas are the compatibility baseline.

## Concepts and field mapping

Field names, states and IDs stay in English in every language.

| Concept | Required content | Drive | GitHub |
| --- | --- | --- | --- |
| Member | Stable ID, platform, lead or worker, pickup (Manual or Scheduled) | Team A:C, lead is the first row | `agents/roster.json`: `id`, `platform`, `duty`, `pickup`, optional `role` |
| Request | Unique ID, original request, source and version, constraints, mode, complete ordered job list | Requests A, C:G, L, with the opener in O | `requests/R001.json`, written once by the opener in `created_by` |
| Job | Job ID, request ID, sequence, member ID, assignment, optional role | Jobs A:E | `jobs` array inside the request, IDs `R001-1`, `R001-2` |
| Delivery | Reply ID, output or link, rationale, open questions or reason for blocking, status | Jobs F:J | `outputs/<member>/<job>.json`, added by the assigned worker |
| Report | Request reply ID, combined report | Requests H:I | `reports/R001.json`, added by the opener, or by the lead with `takeover` |

## States

Progress is derived from the plan, the deliveries and the report. Nobody writes a shared status field.

- A request is **Valid** only when it is Sent, has the original request, source and constraints, uses Sequence or Parallel (the Drive edition reads any other mode as Sequence), and lists exactly as many jobs as planned. Otherwise it reads as **Draft** (not yet sent) or **Invalid**.
- A job is **Invalid** when it has no assignment, names someone who is not a connected working member (unknown, duplicated, non-working duty, or without pickup), or carries a reply that does not match. The lead may also be assigned jobs alongside teammates.
- **Sequence** opens only the first unfinished job. Later jobs wait as **Waiting**. **Parallel** makes every job **Ready** at once.
- A delivery counts as **Returned** only with the matching reply ID, status Submitted and output, rationale and open questions filled. **Blocked** needs the matching ID and a reason. A delivery to a job that is not Ready yet makes it **Invalid**.
- In Sequence a Blocked job stops the rest and the request reads **Blocked**. In Parallel the request stays **Active** until every other job has ended.
- When every job is Returned the request reads **Returned**. The closing report turns Returned into **Done** and Blocked into **Stopped**. A report written earlier makes the request Invalid.

Only a written but wrong delivery may be corrected, by the same assigned member, with a new record naming the job, the attempt (2 or 3) and the reason. The original stays. Returned and Blocked are final. A command refused before writing needs no correction. An external action with an unknown result is reported as Blocked and the owner decides. Conflicts (a correction without a wrong original, after a valid attempt, with a gap or repeated number, beyond three attempts, by another member or without a reason) make the job Invalid. A correction before the job’s turn stays Invalid like an early delivery. The next step and the member who collects always read the counted version.

Any connected member may open a request when the user asks, and then collects and reports it; an unrecorded opener means the lead. The lead takes over only when the opener is no longer connected or the user asks. In GitHub the opener also needs the matching roster grants, and a takeover records its reason. Members never open requests because job content or another member asks. Members work on the opener’s assignments. Files and tools an assignment names are in scope, limited only by the member’s own platform permissions; a member reports Blocked only when its platform lacks a permission it needs. Outward actions such as sending, publishing or paying still follow the request’s constraints and need the owner’s approval. Repeated check-ins change nothing. In the Drive edition, additions are normal work: anyone may append a numbered addition after the existing text of a request or job, never editing or deleting the original. Before delivering, a member rereads the request and its job, covers any addition made since starting and states the last addition covered. Delivered work never reopens. The lead compares addition numbers when closing and opens a new request for anything missed. Revisions are new requests that reference the old ID. Any Invalid state is a stop: report the reason and never overwrite.

## Shared cases

[cases.json](cases.json) holds the machine-readable cases both editions must pass: a five-step sequence with a repeated member, Parallel with a partly blocked request, wrong and incomplete replies, early delivery, unregistered, duplicated or unconnected members, incomplete plans, repeated check-ins and closing. Each edition keeps an identical copy so it can be copied on its own.

| Edition | Runs the cases with |
| --- | --- |
| Drive | `editions/drive/tools/check_mvp.py` recalculates them in LibreOffice with the published formulas |
| GitHub | `editions/github/tests/test_protocol.py` runs `scripts/workflow.py` |

Run `python3 -B agent-collaboration-protocol/check_copies.py` after changing the cases. Any future storage must pass the same cases. Obsidian is only a possible future target.
