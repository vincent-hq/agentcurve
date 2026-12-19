# AgentCurve for Google Drive

**English** · [繁體中文](README.zh-TW.md)

**Copy a Google Sheet and delegate from one chat.** Connect your assistants once, then describe the result you want. No software installation, API keys or Apps Script required.

## 1. Copy the template

**[Copy the English template](https://docs.google.com/spreadsheets/d/111HK9IwDTONZoZ8emtg7P2SV17ith9QPjSK_krcHPRA/copy)** · [Preview the template](https://docs.google.com/spreadsheets/d/111HK9IwDTONZoZ8emtg7P2SV17ith9QPjSK_krcHPRA/edit?gid=0#gid=0)

Sign in to Google and make a copy. You can also open the preview and choose **File → Make a copy**. Keep the copy private. Paste **your copy’s URL** into the yellow cell on Home, B3. The sheet generates a setup message for each assistant.

## 2. Connect just the assistants you need

Team already lists Claude Duet, ChatGPT Dots, Muse and Grok Bot. For this example, leave Muse and Grok Bot on the roster without connecting them.

Check that Dots and Duet can both read and write your copy. Paste the entire Home **B6** message into a dedicated Dots chat and **B5** into a dedicated Duet chat. For a first run, append “Do not schedule” to both. Look for Manual in both Team rows.

### Add another assistant

The four names are examples. Any assistant that can read and write **the same private Google Sheet** can join. Separate chats can have separate IDs even on the same platform.

1. Ask the lead to add a reviewer named Review-05 to Team with your preferred platform. Or enter a unique ID (letters, digits and hyphens) and platform in A and B on the next free row.
2. Paste that row’s setup message from E into the new chat. Check for Manual or Scheduled in C. A roster entry alone does not grant access.

PM-01 in Team row 2 is the single lead. To choose another platform, change B2 in a fresh copy, keep the ID and give E2 to your preferred lead.

## 3. Tell Duet what you want

> Duet, name our 20-minute Friday lunchtime online reading group and write an invitation. Ask Dots to draw a square illustration based on the final copy. Bring me both pieces together. Don’t publish anything yet.

| Assistant | What happens | What you can see |
| --- | --- | --- |
| Duet | Drafts the invitation and assigns the artwork | Requests holds the original brief and final copy. Jobs shows the art assignment. |
| Dots | Reads the copy and uses its image tool | Jobs records the image link or explains what prevented delivery. |
| Duet | Collects the result and replies | Lead report in Requests holds the copy and image link or the reason work stopped. |

In manual mode, tell Dots “AC Check in” after Duet assigns the work. Once the image is ready, tell Duet “AC Check in”. The draft travels through the sheet. If you don’t have an image tool, [try a text-only handoff](docs/en/mvp.md).

Where supported, the default setup requests a native check every ten minutes. Confirm the actual interval and quota use. If a platform cannot send a proactive reply, say “AC Check in” to Duet to collect the report.

## Find your way around the sheet

| Tab | What it tells you |
| --- | --- |
| Home | Where to enter the copy’s URL and get each setup message |
| Team | Who is connected, how they check in and what they last did |
| Rules | When each assistant should pick up work and where to report it |
| Requests | The original brief, progress and lead report for each request |
| Jobs | The assignee, instructions, result and open questions for each step |
| View | Steps grouped by state, with the assignee and source. Keep the original rows in order. |
| Fixes | Corrections that preserve the original. Follow Counted in Jobs to find the effective version. |
| Settings | This copy’s version, release date, data schema and official template links |

## Optional read-only board

If you would rather check progress on one screen, deploy the [read-only handoff board](docs/en/dashboard.md) with your own account. It shows who picks up next, what is stuck and where results are, and never writes to the sheet. Try the local demo first; the sheet works the same without it.

## One request can have many steps

> Have Dots outline the post, Muse research it, Dots write the draft, Review-05 review it and Dots revise it. Bring me the result without publishing.

All five steps share one request ID. Workers can return for later steps. Sequence runs in order by default. Ask for Parallel only for independent work. For changes after dispatch, open a new request referencing the original ID.

Members, requests and jobs are appended. Formulas extend automatically. The lead adds rows at the bottom when needed. If the connector can only edit existing cells, add rows at the bottom of that tab yourself. Preserve IDs by keeping rows in order. Never delete, insert between records or overwrite formulas. Google Sheets capacity and provider quotas still apply.

Older copies do not update automatically. Stop old schedules, retain the old sheet for reference and connect the team to a fresh copy.

## Check for updates

Home shows the version of your copy. Open the official template from Home row 17 and compare versions. Row 18 creates a new copy. Settings stores the release metadata for assistants. You can ask the lead to read both versions and summarize the changes without writing anything. This requires access to the official template.

If schema_version differs or is missing, check compatibility before moving records. Back up the original and follow the upgrade steps in Home rows 19–20. Copying the latest template does not migrate your data.
