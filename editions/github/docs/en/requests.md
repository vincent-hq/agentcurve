# Requests and handoffs

Delegate once in your usual chat. The lead plans the steps, each worker reads only its own job and the upstream work it needs, and the lead brings back one report. The states match the Drive edition and are checked against the same [shared cases](../../protocol/cases.json).

## First use

1. Copy this folder on its own into a fresh private repository. Keep one lead and at least one worker in the [roster](../../agents/roster.json). Each member has a stable ID and may be a different platform or another chat on the same platform. Roles such as planner or writer are optional, per member or per job.
2. The owner sets each member's `pickup` to `Manual` or `Scheduled`. A member without pickup cannot receive jobs. Commit the roster before anyone relies on it.
3. Paste one setup message into each chat, replacing the bracketed parts. Test with fictional work first. If a tool can only search files, it will say so and you hand over the files yourself.

> You are [lead], the lead of this team. Stay in this chat. The workspace is [path or private repository and branch]. Read AGENTS.md and docs/en/requests.md now, confirm your ID, grants and pickup in agents/roster.json, and report whether you can read and write the workspace and run python3. When I delegate, keep my original words and constraints, then create the complete plan once with scripts/ac.py dispatch. When I send “AC Check in” by itself, check once: collect, report and reply here. Do not create schedules, enable Actions or act outside the workspace.

> You are [writer]. Take only your own jobs. Stay in this chat. The workspace is [path or private repository and branch]. Read AGENTS.md and docs/en/requests.md now, confirm your ID, grants and pickup in agents/roster.json, and report whether you can read and write the workspace and run python3. When I send “AC Check in” by itself, check once, do your first Ready job with your own tools and deliver it. Do not create schedules or act outside the workspace.

4. Then tell the lead, for example: “Have planner design a 30-minute workshop, then have writer write the invitation from the agenda, then have planner check the timing. Drafts only.” The three steps share one request. You never move content between chats, edit JSON or run Git yourself.

## Commands

Run from the workspace root. `--workspace` is required so the tools never depend on a parent folder. `--as` is the caller's claim, not proof of identity.

| Who | Command | What it does |
| --- | --- | --- |
| Anyone | `python3 -B scripts/ac.py --workspace . checkin --as ID` | AC Check in: one read-only check. Workers see their first Ready job, the lead sees what to collect. |
| Lead | `dispatch --as lead --plan plan.json` | Writes the complete request once. See the [example plan](../../examples/team/plan.json). Simple plans can use `--request`, `--source`, `--constraints`, `--mode` and repeated `--job ID TEXT`. Add `--revises R001` for a revision. |
| Worker | `read --as ID --job R001-2` | Shows the original request, your assignment and, in Sequence, the earlier deliveries. Nothing else. |
| Worker | `deliver --as ID --job R001-2 --output TEXT --rationale TEXT --open-questions TEXT` | Adds your delivery once. Use `--output-file` for long work. Write None when there is nothing to say. |
| Worker | `block --as ID --job R001-2 --reason TEXT` | Records why you cannot finish. |
| Lead | `collect --as lead --request R001` then `report --as lead --request R001 --summary TEXT` | Reads all deliveries, then closes the request as Done or Stopped. |
| Anyone | `status --as ID` | Progress you are allowed to see. |
| Before commit | `verify-change --as ID --base origin/main` | Checks changed files against the roster at the trusted base. |

Every write re-reads the latest state, refuses an existing file and reads back the result. Repeated check-ins write nothing. Conflicts stop the tool. Run `python3 -B scripts/check.py` to validate the roster and every request.

## Without the tool

If an assistant can read and write files but cannot run Python, it follows the same rules by hand. The lead adds `requests/R001.json` with `id`, `created_by`, `original_request`, `source`, `constraints`, `mode`, `job_count`, `jobs` (each with `id`, `agent`, `assignment` and optional `role`) and `dispatch` set to `Sent` last. A worker adds `outputs/<own ID>/<job ID>.json` with `reply_id`, `agent`, `status` (`Submitted` or `Blocked`), `output`, `rationale` and `open_questions`. The lead adds `reports/R001.json` with `reply_id` and `report`. Never edit an existing file. Someone who can run the check should confirm the result.

## Sync

Within one folder, nothing else is needed. Across devices or connectors, each member runs `git pull --ff-only` before a check-in, then stages only its new file, runs `verify-change`, commits with an `[ID]` prefix and pushes to the confirmed private remote. Stop on conflicts and never force push. See [Sync and review](workflows.md), [Permissions](permissions.md) and [Wake-up options](wake.md).

The older round-by-round relay in tasks/, role cards, decisions, priorities and knowledge remain available as advanced options.
