# AgentCurve handoff protocol

**English** · [繁體中文](README.zh-TW.md)

The protocol describes what a handoff means, not where it is stored. The Drive edition keeps it in a Google Sheet and the GitHub edition in a private repository. Each edition manages its own version, tools, wake-up schedule and data location. The current Drive formulas are the compatibility baseline.

## Concepts and field mapping

Field names, states and IDs stay in English in every language.

| Concept | Required content | Drive | GitHub |
| --- | --- | --- | --- |
| Member | Stable ID, platform, lead or worker, pickup (Manual or Scheduled) | Team A:C, lead is the first row | `agents/roster.json`: `id`, `platform`, `duty`, `pickup`, optional `role` |
| Request | Unique ID, original request, source and version, constraints, mode, complete ordered job list | Requests A, C:G, L | `requests/R001.json`, written once by the lead |
| Job | Job ID, request ID, sequence, member ID, assignment, optional role | Jobs A:E | `jobs` array inside the request, IDs `R001-1`, `R001-2` |
| Delivery | Reply ID, output or link, rationale, open questions or reason for blocking, status | Jobs F:J | `outputs/<member>/<job>.json`, added by the assigned worker |
| Report | Request reply ID, combined report | Requests H:I | `reports/R001.json`, added by the lead |

## States

Progress is derived from the plan, the deliveries and the report. Nobody writes a shared status field.

- A request is **Valid** only when it is Sent, has the original request, source and constraints, uses Sequence or Parallel, and lists exactly as many jobs as planned. Otherwise it reads as **Draft** (not yet sent) or **Invalid**.
- A job is **Invalid** when it has no assignment, names someone who is not a connected worker (unknown, duplicated, the lead, or without pickup), or carries a reply that does not match.
- **Sequence** opens only the first unfinished job. Later jobs wait as **Waiting**. **Parallel** makes every job **Ready** at once.
- A delivery counts as **Returned** only with the matching reply ID, status Submitted and output, rationale and open questions filled. **Blocked** needs the matching ID and a reason. A delivery to a job that is not Ready yet makes it **Invalid**.
- In Sequence a Blocked job stops the rest and the request reads **Blocked**. In Parallel the request stays **Active** until every other job has ended.
- When every job is Returned the request reads **Returned**. The lead's report turns Returned into **Done** and Blocked into **Stopped**. A report written earlier makes the request Invalid. Closing a request never approves an external action.

Repeated check-ins change nothing. Revisions are new requests that reference the old ID. Any Invalid state is a stop: report the reason and never overwrite.

## Shared cases

[cases.json](cases.json) holds the machine-readable cases both editions must pass: a five-step sequence with a repeated member, Parallel with a partly blocked request, wrong and incomplete replies, early delivery, unregistered, duplicated or unconnected members, incomplete plans, repeated check-ins and closing. Each edition keeps an identical copy so it can be copied on its own.

| Edition | Runs the cases with |
| --- | --- |
| Drive | `editions/drive/tools/check_mvp.py` recalculates them in LibreOffice with the published formulas |
| GitHub | `editions/github/tests/test_protocol.py` runs `scripts/workflow.py` |

Run `python3 -B protocol/check_copies.py` after changing the cases. Any future storage must pass the same cases. Obsidian is only a possible future target.
