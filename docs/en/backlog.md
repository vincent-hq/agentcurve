# AgentCurve backlog

**English** · [繁體中文](../zh-TW/backlog.md)

2026-12-19 · Prioritize a successful first handoff, clear explanations when work stops and preservation of earlier results. Open items are proposals. Attach test results or a walkthrough before closing them.

## Verified in GitHub 6f1e169

- [x] Sequence checks upstream read grants before dispatch and again on delivery. An Invalid request prevents reading a ready job, delivering it or marking it blocked.
- [x] Observers can read authorized reports and cannot hold write grants. Lead dispatch is the default. Owner-led rounds are optional.
- [x] GitHub passed 29 tests. Each Drive locale passed 29 workflow cases, 24 shared cases and five setup prompts. These offline tests do not verify live cross-platform scheduling.

## P0 · Prevent stalled work and incorrect decisions

Reviewed through 3a04bb4 on 2026-12-19. GitHub passed 46 tests and a fresh dispatch-to-close run in each language. Both Drive 0.5.0-dev builds passed 29 MVP cases, 41 shared cases, five setup prompts and six row-order scenarios each. Native Sheets tests covered step-four recovery, suspension and restoration after sorting, deletion warnings and a mismatch in row 5,001. The Drive 0.5.0 release followed manual Duet and Dots handoffs in both languages and a fix for single-job views. Only local notice claims and deduplication were tested. The [capability matrix](quick-start.md) tracks pending checks for scheduling, visibility across accounts and external triggers.

- [x] **GH-01 · Consistent report permissions.** In a test copy, after revoking the lead’s upstream read grant, report rejected closure but verify-change accepted an equivalent manually added report. Apply lead_needs against the trusted roster in both paths and check the reporting lead and request ID. Both paths must reject missing grants and accept valid ones. A claimed ID cannot authenticate a person.
- [x] **GH-02 · Missing versus damaged reports.** With all jobs returned and a report containing `{}`, check.py passes and checkin requests collection, but report refuses to overwrite the file. Only a missing file means no report. Empty, malformed and incomplete reports must identify the file, explain the issue and offer a safe recovery step. Preserve the original and never rerun completed work.
- [x] **AC-01 · Recover a single step.** Distinguish rejected writes, stored invalid deliveries, legitimate Blocked states and uncertain external outcomes. Only stored invalid deliveries enter correction. Record the original ID, reason, actor and attempt number. Cap attempts. Never redo successful steps. Confirm uncertain outcomes with the owner before repeating external actions. For GitHub, evaluate append-only files such as `R001-4.a2.json` and accept only valid corrections by the assigned worker. For Drive, evaluate a separate correction log linked by original IDs. Define conflicts, limits and invalidation before extending the [shared fixtures](../../protocol/cases.json). Test failure at step four of five, release of step five after repair, incorrect reply_id, missing fields, duplicates, unauthorized attempts and exhausted retries.
- [x] **DR-01 · Protect identifiers.** Request IDs depend on row numbers and job IDs on occurrence order. Start with formula warnings and a separate read-only sorted view. Keep the source rows in order. Test accidental sorting, deletion and restoration on fictional data. Stop dispatch when links are uncertain. Do not move historical rows before introducing stable IDs.
- [x] **AC-02 · First connection and notifications.** Add a bilingual matrix by platform, plan, date and evidence. Test reading, creating, reading back, visibility to a second member, scheduling and external triggers separately. Distinguish tested, user-reported and unknown capabilities. Match leads to dispatch and collection, manual specialists to delivery, and optional messengers to existing integrations. With the owner’s choice of channel and recipient, an existing LINE, Slack or Discord integration may send a minimal reminder such as “R001 returned. Tell the next worker AC Check in.” Exclude briefs, results and private links. Deduplicate events. Keep manual operation independent. Test notifying a person separately from starting another agent.
- [x] **UX-01 · Align examples and acceptance criteria.** The walkthrough checks for a title carried from Dots to Muse without asking Dots to invent one. Request and reuse the title or check an explicit constraint. Explain how planner and writer in the advanced relay relate to the default member IDs. Walk through both locales from fresh copies.

## P1 · Readability and ongoing operation

- [ ] **DR-02 · Private read-only dashboard.** Use fictional data first. Test whether a newcomer can identify the next worker, the blocker and the output in ten seconds. See the design below.
- [ ] **AC-03 · Archiving and performance.** Measure Drive recalculation and GitHub pickup with 100, 500 and 1,000 synthetic requests. Publish conditions, guidelines and restoration steps without assuming a fixed cap. Archive only complete Done or Stopped bundles including outputs and reports. Scan active work by default, allow history lookup, preserve grants and revision links, and never reuse IDs. For Drive, offer optional rollover after active work is finished. Back up, stop old schedules, retain a private index of old sheets, copy the roster, reconnect and test. Defer in-sheet archiving until both request and job IDs are stable.
- [ ] **GH-03 · Synchronization and Actions.** Test simultaneous deliveries from two clones and a rejected second push. Confirm remote, branch and a clean tree. Consider rebasing only the caller’s unpublished commits. Stop on conflict, never force push and recheck both deliveries and current grants. The [Actions example](../../editions/github/docs/en/wake.md) leaves inbox.txt in the worktree, causing verify-change to reject it. Use runner temporary storage, distinguish failed checks from idle results and keep automation disabled until verified end to end.

### DR-02 · One click from Home after setup

After one-time setup and consent, a user opens a bookmarkable `script.google.com/macros/s/…/exec` URL from Home in a private copy. Retain the script-free workflow. Compare personal and shared deployment steps. Copying a sheet alone does not provision a web app URL.

| View | Data and interactions |
| --- | --- |
| Needs attention | Prioritize Invalid, Blocked, results awaiting collection and Ready work. Explain the next step and offer to copy “AC Check in” without triggering it. |
| Team | Show Team members, pickup mode and last reported action. Mark missing times unknown. Ready does not indicate a running or online assistant. |
| Handoffs | Join Jobs by request ID. Use HTML cards and a scrollable SVG diagram for Sequence and Parallel. Provide a stacked mobile list, selectable text and keyboard access. |
| Results | Expand one request to view reports, open questions and validated links. Show the last successful read and offer manual refresh. |

Run the [Apps Script web app](https://developers.google.com/apps-script/guides/web) as the accessing user. Bind each user’s copy by ID without relying on an [active spreadsheet](https://developers.google.com/apps-script/guides/bound). Evaluate the [read-only Sheets API scope](https://developers.google.com/workspace/sheets/api/scopes), explain its reach and assess [Google authorization review](https://developers.google.com/apps-script/guides/services/authorization). Never let arbitrary visitors read sheets under the deployer’s identity. Avoid cross-user caches and content logs. Render cell data as text. The prototype must not write, dispatch work, introduce a separate database or load external analytics.

Test two accounts, denied and revoked access, incorrect file, incompatible schema, empty sheet, partially blocked parallel work, long text, mobile layout and offline operation. Never expose another user’s data or present a failed read as an empty inbox.

## P2 · Wait for demonstrated demand

- [ ] **AC-04 · Event pickup.** Confirm a supported receiver before considering Event or Webhook. Authenticate sources, deduplicate and reread current state. Events cannot grant permission or close requests. Retain Manual and Scheduled compatibility and manual fallback.

## Out of scope for this cycle

Coding-specific multi-file diffs and PR revision loops, DAGs and conditional branching, hosted backends or databases, dedicated webhook relays, a custom MCP server and a broader CLI ecosystem. Revisit only after repeated real-world demand.
