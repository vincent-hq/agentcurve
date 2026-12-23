# GitHub edition and the Agent Collaboration Protocol: design draft

The goal: you delegate once in your usual chat, the member you ask divides the work, members read upstream results themselves and the member you asked reports back. Drive uses a spreadsheet and GitHub a private repository. The shared protocol describes the result of a handoff. Each edition handles storage, wake-ups and permissions itself. This document is a design. The edition guides and tests show what is implemented.

## First use

1. Copy the GitHub edition on its own into a new private repository. Name one lead and at least one member. Each member has a stable ID and may be a different platform or another chat on the same platform. Permissions are bound to IDs. Roles such as planner, writer or reviewer are optional on each assignment.
2. Paste a setup message once into each chat to confirm the workspace, branch, member ID, read/write ability and wake-up method. Validate with fictional work first. If a connector can only search, say clearly that manual transfer is needed. No automatic sync by default.
3. Tell any connected member “Have Kobayashi plan a 30-minute workshop, then have Wen write the invitation from the agenda, then have Kobayashi check the timing. Drafts only.” The three steps share one request. That member saves the original text and constraints before dispatching. Each pickup reads only this request’s data within its grants and writes back its result. You never move content, edit JSON or run Git.
4. Sending “AC 開工” or “AC Check in” by itself checks once. Existing conversations continue as usual. The round-by-round review, role cards, decision log, priorities and knowledge base remain advanced options.

## Agent Collaboration Protocol

The root agent-collaboration-protocol/ folder defines semantics, field mapping and machine-readable cases shared by both editions. Current Drive behavior is the compatibility baseline. Versioning, tool choice, platform scheduling and data location stay with each edition. Future storage must pass the same cases. Obsidian is only a possible future target.

| Concept | Required content | Drive | GitHub proposal |
| --- | --- | --- | --- |
| Member | Stable ID, platform, lead or worker, pickup method | Team | Keep agents/roster.json, avoiding two rosters |
| Request | Unique ID, original request, source and version, constraints, mode, complete ordered job list | Requests | requests/REQUEST_ID.json, complete plan created once by the opener |
| Job | Job ID, request ID, sequence, member ID, assignment, optional role | Jobs | jobs array inside the plan, each with its own ID |
| Delivery | Reply ID, output or link, rationale, open questions or reason for blocking | Jobs reply columns | outputs/MEMBER_ID/JOB_ID.json, added by the worker |
| Report | Request reply ID, combined report, closing state | Requests report columns | reports/REQUEST_ID.json, added by the opener, or the lead as a takeover |

- A request may have any positive number of steps and one member may take part several times. Only a complete, valid Sent plan can be picked up. Stop and state the reason for missing items, duplicate IDs, unregistered members, mismatched replies or overreach.
- Sequence opens only the first unfinished step. The others wait. Parallel makes independent steps Ready together. A worker’s Submitted with every field filled counts as Returned. Blocked halts the rest of a sequence. In parallel it waits for the other jobs to end. After the opener reports, the request becomes Done or Stopped.
- Progress is derived from the plan and deliveries, so several people never rewrite one shared status. Re-read the latest version before delivering or closing and compare identity, job ID, order and existing files. Repeated wake-ups never redo work. Stop on conflict, never overwrite. Revisions open a new request citing the old ID. Keep human acceptance.
- GitHub provides offline-verifiable operations to dispatch, list pending work, deliver, block and collect, plus instructions for handing off with files alone. Tools use an explicit workspace and never depend on a monorepo parent folder. The old roster and tasks/ history need a compatible path without silent permission escalation.

## GitHub-specific management

- Members keep can_write and gain can_read. Unauthorised paths are denied by default. Workers see only requests they opened or are assigned to and the necessary upstream results. Members add only their own assigned deliveries, and the plans and reports of requests they open within their grants. The lead closes another member’s request only as a recorded takeover. The owner manages roster, settings, scripts, rules, workflows and personal acceptance. Provide a read-only member example. Reject path escapes, symlink bypasses, impersonated outputs and duplicate deliveries.
- Check changes against the trusted existing roster, so a change cannot approve itself with permissions it adds. Read and write limits inside the tools constrain only operations done through them. Command-line IDs, file names and commit prefixes cannot authenticate anyone. Members sharing a credential are one identity to GitHub.
- GitHub repository permissions decide visibility. For true read isolation, use separate private repositories and credentials and exchange only approved content. Optionally use a separate GitHub App identity, protected branches, required checks and CODEOWNERS review to control merges. File path filters only control when a workflow triggers.

## Wake-up options

Each member independently chooses manual, platform-native checks or the optional GitHub Actions integration. A wake-up only reminds the executor to check pending work. It cannot grant permissions or skip pickup rules. Actions can run a supported tool such as Claude Code on push, schedule or manual trigger. It cannot be guaranteed to wake the user’s existing chat window. List authentication, usage and cost. Without setup, manual mode still completes the flow.

The template enables no workflow. It only provides inactive integration notes and event examples, avoiding public-comment dispatch, duplicate triggers and secrets reaching untrusted content. A separate runner must be bound to a trusted identity and branch, use least privilege and recheck pending work. Never enable automation or change remote settings on its own.

## Acceptance criteria

- Both editions validate the same cases: a five-step sequence, repeated members, partly blocked parallel work, wrong replies, early delivery, repeated check-ins and closing. Keep the existing Drive formulas and tests.
- The GitHub edition also verifies read-only members, unauthorised reads, cross-member writes, path escapes, self-escalation, legacy roster compatibility and two parallel deliveries that never overwrite each other. Complete one fictional end-to-end flow in an independently copied folder.
- Home pages, quick starts, setup prompts, security notes and examples agree in both languages. Clearly separate what is tested, optional and unsupported.

## Official references

[GitHub Actions events](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows) · [Claude Code GitHub Actions](https://code.claude.com/docs/en/github-actions) · [Repository roles](https://docs.github.com/en/organizations/managing-user-access-to-your-organizations-repositories/managing-repository-roles/repository-roles-for-an-organization) · [CODEOWNERS](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-code-owners)
