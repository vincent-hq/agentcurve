# AgentCurve for Google Drive

**English** · [繁體中文](README.zh-TW.md)

**Copy a Google Sheet and delegate from one chat.** Connect your assistants once, then describe the result you want. No software installation, API keys or Apps Script required.

## 1. Copy the template

**[Copy the English template](https://docs.google.com/spreadsheets/d/111HK9IwDTONZoZ8emtg7P2SV17ith9QPjSK_krcHPRA/copy)** · [Preview the template](https://docs.google.com/spreadsheets/d/111HK9IwDTONZoZ8emtg7P2SV17ith9QPjSK_krcHPRA/edit?gid=0#gid=0)

Sign in to Google and make a copy. You can also open the preview and choose **File → Make a copy**. Keep the copy private. Paste **your copy’s URL** into the yellow cell on Home, B3. The sheet generates a setup message for each assistant.

## 2. Connect just the assistants you need

Team already lists Claude Duet, ChatGPT Dots, Muse and Grok Bot. For this example, leave Muse and Grok Bot on the roster without connecting them.

Check that Dots and Duet can both read and write your copy. Paste the entire Home **B6** message into a dedicated Dots chat and **B5** into a dedicated Duet chat. For a first run, append “Do not schedule” to both. Look for Manual in both Team rows.

## 3. Tell Duet what you want

> Duet, name our 20-minute Friday lunchtime online reading group and write an invitation. Ask Dots to draw a square illustration based on the final copy. Bring me both pieces together. Don’t publish anything yet.

| Assistant | What happens | What you can see |
| --- | --- | --- |
| Duet | Drafts the invitation and assigns the artwork | Requests holds the original brief and final copy. Jobs shows the art assignment. |
| Dots | Reads the copy and uses its image tool | Jobs records the image link or explains what prevented delivery. |
| Duet | Collects the result and replies | Lead report in Requests holds the copy and image link or the reason work stopped. |

In manual mode, tell Dots “Check in” after Duet assigns the work. Once the image is ready, tell Duet “Check in”. The draft travels through the sheet. If you don’t have an image tool, [try a text-only handoff](docs/en/mvp.md).

Where supported, the default setup requests a native check every ten minutes. Confirm the actual interval and quota use. If a platform cannot send a proactive reply, say “Check in” to Duet to collect the report.

## Find your way around the sheet

| Tab | What it tells you |
| --- | --- |
| Home | Where to enter the copy’s URL and get each setup message |
| Team | Who is connected, how they check in and what they last did |
| Rules | When each assistant should pick up work and where to report it |
| Requests | The original brief, progress and lead report for each request |
| Jobs | The assignee, instructions, result and open questions for each step |

## How do I continue a longer workflow?

One project can span several requests. The template reserves three Jobs rows per request ID. For steps four and five, wait for the first report and tell Duet what to do next.

> Open a new request using the results of R001. Ask Muse to fact-check the copy, then have Dots revise it based on those findings. Return the revision to me without publishing it.

Replace R001 with the previous request ID. Duet records the follow-up under a new ID and keeps the earlier results available for review.

## When do I need a new copy?

The template starts with 24 request IDs (R001–R024). Opening a request uses one ID. Progress checks, jobs and reports share that ID. Completed requests keep their IDs for reference.

When no Requests row shows Empty, all preconfigured IDs are in use. Google Sheets can hold more rows, but inserting blank rows alone will not create the matching Jobs and formulas. Keep rows in order. Disable old schedules, copy a fresh template, update Home B3 and reconnect the team. Connected assistants may see the entire sheet. Each platform handles its own permissions and publishing confirmations.
