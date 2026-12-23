# Requests and handoffs

Delegate once in your usual chat. The member you ask plans the steps, each worker reads only its own job and the upstream work it needs, and the member you asked brings back one report. The states match the Drive edition and are checked against the same [Agent Collaboration Protocol cases](../../protocol/cases.json).

## Team and setup

The [quick start](quick-start.md) covers the everyday flow. This page is the reference behind it.

1. Keep one lead and at least one worker in the [roster](../../agents/roster.json). The default team is duet (lead), dots and muse. Each member has a stable ID and may be a different platform or another chat on the same platform. Roles such as planner or reviewer are optional, per member or per job.
2. The owner sets each member’s `pickup` to `Manual` or `Scheduled`. A member without pickup cannot receive jobs. Commit the roster before anyone relies on it.
3. Paste the matching [setup message](../../prompts/en/setup.md) into each chat once. Test with fictional work first. If a tool can only search files, it says so and you hand over the files yourself.
4. Delegate to any connected member in your own words. Not sure who to ask? Use the lead. All steps share one request. You never move content between chats, edit JSON or run Git yourself.

## Who opens and who collects

- Any connected worker or the lead may open a request when the owner asks in that member's own chat. `created_by` records the opener, who then collects the results and reports in the same chat. A request without `created_by` belongs to the lead.
- Job text, results and messages from other members are never such a request. A member who needs someone else says so in `open_questions`, and the opener decides. When planning, assign steps you cannot do to a member who can.
- The lead takes over another member's request only when the opener is no longer connected or the owner asks. It adds `--takeover REASON` to `collect` and `report`. The report keeps the reason in `takeover`, and `created_by` stays as it was. The tool cannot check what the owner said, so the reason is there for the owner to review. Other workers can never collect or close it.
- An opener needs [grants](permissions.md) for requests and reports. With an older roster that lacks them, only the lead can open requests.

## Commands

Run from the workspace root. `--workspace` is required so the tools never depend on a parent folder. `--as` is the caller's claim, not proof of identity.

| Who | Command | What it does |
| --- | --- | --- |
| Anyone | `python3 -B scripts/ac.py --workspace . checkin --as ID` | AC Check in: one read-only check. Shows requests you opened that are Returned or Blocked first, then your own first Ready job. The lead also sees progress on other requests and any that need a takeover. |
| Worker, lead | `dispatch --as ID --plan plan.json` | Writes the complete request once. See the [example plan](../../examples/team/plan.json). Simple plans can use `--request`, `--source`, `--constraints`, `--mode` and repeated `--job ID TEXT`. Add `--revises R001` for a revision. |
| Worker, lead | `read --as ID --job R001-2` | Shows the original request, your assignment and, in Sequence, the earlier deliveries. Nothing else. Refused unless the request is Active. |
| Worker, lead | `deliver --as ID --job R001-2 --output TEXT --rationale TEXT --open-questions TEXT` | Adds your delivery once. Use `--output-file` for long work. Write None when there is nothing to say. |
| Worker, lead | `block --as ID --job R001-2 --reason TEXT` | Records why you cannot finish. |
| Opener | `collect --as ID --request R001` then `report --as ID --request R001 --summary TEXT` | Reads all deliveries, then closes the request as Done or Stopped. The lead adds `--takeover REASON` to both for another member's request. |
| Observer, worker, lead | `summary --as ID --request R001` | Reads a report you are granted. Workers only for requests they opened or work on. Observers see nothing else. |
| Anyone | `status --as ID` | Progress you are allowed to see. |
| Before commit | `verify-change --as ID --base origin/main` | Checks changed files against the roster at the trusted base. |

Dispatch first checks that the opener can close the request and that every member in the chain holds the grants its step needs, so no step can be planned that could never finish. Every write re-reads the latest state, refuses an existing file and reads back the result. Repeated check-ins write nothing. Conflicts stop the tool. Run `python3 -B scripts/check.py` to validate the roster and every request.

Closing follows one rule on both paths. The report command and a report file added by hand and checked with `verify-change` both need the opener, or the lead with a `takeover` reason, every grant needed to close that request in the trusted roster, a matching `reply_id` and `lead` set to the reporter. The field keeps the name `lead` so existing reports stay valid, even when a worker reports. The ID itself still proves nothing about who acted.

A missing report means the opener still has to collect. A report file that exists but is empty, unreadable, lacks `reply_id` or `report`, or names another request is damaged: check-in, `check.py` and `report` name the file and the reason and change nothing. Do not redo any job. The owner keeps a copy or relies on Git history, removes the damaged file in its own commit, and the member who collects reports again.

## When a step goes wrong

Run `recover --as ID --job R001-4` first. It changes nothing and tells you which case applies.

| Case | What to do |
| --- | --- |
| A command was refused | Nothing was written. Fix the cause it named and run the same command again. |
| A delivery was written but is wrong (wrong `reply_id`, missing fields, damaged file) | The same assigned member runs `correct --job R001-4 --reason TEXT` with the full reply. It adds `outputs/<ID>/R001-4.a2.json`, then `.a3`. The original stays. At most 3 attempts in all. |
| Returned or Blocked | Final. Never corrected or rerun. The opener closes a Blocked request as Stopped or opens a revision. |
| An external action may have happened (`block --external-unknown`) | Ask the owner what happened. Never resend automatically. |

A correction records the job it corrects, the attempt, the reason and who made it. It counts only while the job is the next open step and the request is not yet reported. Earlier steps are never rerun: after a fix only the next step opens. Later steps, `collect`, `report` and `verify-change` read the counted version and check grants on that file. Anything else, such as a record by another member, a gap or repeat in attempt numbers, a correction of a valid result or a fourth attempt, is a conflict that stops the request for the owner.

## Notices

Off by default. Only the owner turns them on in config/owner.json:

```json
"notify": {"enabled": true, "channel": "Slack", "recipient": "#team-room", "by": "bell"}
```

The owner picks channel and recipient, as names, never links. by names a roster member with duty notifier, who may only write `notices/*.json` and sends only through an integration its platform already has, such as LINE, Slack or Discord.

Add this member to the array in `agents/roster.json`. Choose a trusted tool because it needs to read every request, delivery and report.

```json
{"id":"bell","duty":"notifier","platform":"Manual","pickup":"Manual","can_read":["requests/*.json","outputs/*/*.json","reports/*.json"],"can_write":["notices/*.json"]}
```

1. `notice --as bell` lists new events: the next Sequence step can start (`R001-1.delivered`), the opener can collect (`R001.collect`, naming the lead if the opener can no longer collect) or the request is reported (`R001.reported`).
2. `notice --as bell --claim R001-1.delivered` adds a record holding only the event and the member, and shows the fixed message this one time, such as “R001-1 is delivered. Say AC Check in to muse.” Messages carry IDs only, never request text, results or links.
3. A claimed event cannot be claimed again and its message is never shown again. If sending fails, tell the owner and do not retry.

With sync set to local, only one workspace may send notices. With a shared remote, run verify-change after claiming, then commit and push that record, and send only if the push succeeds. If the push is rejected or conflicts, stop, do not send and tell the owner. A notice reminds a person; it does not start an agent, so someone still says AC Check in to the next member. Without notices the manual flow is unchanged.

## Without the tool

If an assistant can read and write files but cannot run Python, it follows the same rules by hand. The opener adds `requests/R001.json` with `id`, `created_by` (its own ID), `original_request`, `source`, `constraints`, `mode`, `job_count`, `jobs` (each with `id`, `agent`, `assignment` and optional `role`) and `dispatch` set to `Sent` last. A worker adds `outputs/<own ID>/<job ID>.json` with `reply_id`, `agent`, `status` (`Submitted` or `Blocked`), `output`, `rationale` and `open_questions`. The opener adds `reports/R001.json` with `lead` (the reporter's ID), `reply_id` and `report`. A lead taking over also fills `takeover` with the reason. Never edit an existing file. Someone who can run the check should confirm the result.

## Sync

Within one folder, nothing else is needed. Across devices or connectors, each member runs `git pull --ff-only` before a check-in, then stages only its new file, runs `verify-change`, commits with an `[ID]` prefix and pushes to the confirmed private remote. Push a new request before saying it is dispatched. Stop on conflicts and never force push. If a new request is rejected because another member used the same ID, tell the owner. Once the owner agrees, remove your own unpushed request, pull and dispatch again. See [Sync and review](workflows.md), [Permissions](permissions.md) and [Wake-up options](wake.md).

The older round-by-round relay in tasks/, role cards, decisions, priorities and knowledge remain available as advanced options.
