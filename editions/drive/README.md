# AgentCurve for Google Drive

**English** · [繁體中文](README.zh-TW.md)

**Give any connected agent a brief and get the result in the same chat.** All you need is a Google Sheet that both agents can edit.

## Platform requirements and connectors

US accounts · Official documentation checked December 21, 2026. Plan eligibility varies by region and organization. An administrator may need to enable the app. Before paying for a plan, confirm the exact actions available in your chat.

| Agent | Plan or eligibility | Connection and edit check |
| --- | --- | --- |
| [Claude Duet](https://support.claude.com/en/articles/17631495-get-started-with-claude-duet) | Pro, Max, Ultra or enabled Team. Enterprise requires beta access. | Connect [Google Drive](https://support.claude.com/en/articles/10166901-use-google-workspace-connectors). Test an edit to an existing cell in Duet. |
| [ChatGPT Dots](https://help.openai.com/en/articles/20001530-getting-started-with-your-dot) | Eligible Plus or Pro accounts, or an enabled Business, Enterprise, Edu or Healthcare workspace | Enable [Google Drive with Sheets actions](https://help.openai.com/en/articles/10929079-google-drive-app-and-setup-in-chatgpt). Check that your dot can save a change. |
| [Gemini Tasks](https://support.google.com/gemini/answer/17094507?hl=en) | Eligible personal account. Basic daily scheduling can be free. | Connect Google Workspace. Shared spreadsheet edits require review and confirmation. |
| Grok Bot or Meta Muse | Minimum plan unverified | Verify both reading and editing an existing Sheet. Search or upload alone is insufficient. |

**Scheduling.** Start manually. On a disposable sheet, have each agent read a test value, change it and read it back. Verify the change from the other chat. Repeat on a schedule before relying on unattended work. We haven’t verified unattended writes for these accounts. [Gemini task schedules](https://support.google.com/gemini/answer/17094710?hl=en) differ from scheduled actions in chat. Free and AI Plus allow up to one daily run in a general time window. AI Pro and Ultra offer more timing options.

## 1. Choose two agents

[Set up your team](https://velocitycurve.ai/en/agentcurve#setup). Start with the agent you usually talk to. That’s your lead. Pick a second agent or type a name. Make a private copy when prompted, then paste its URL back into the wizard. You can leave the sheet untouched.

## 2. Connect the team

Use a fresh chat for each agent and each copy. Send the worker’s message first, then the lead’s. The lead will ask for three book club names and turn one into a two-line invitation. Nothing gets sent. To move things along, say “AC Check in” to the worker, then to the lead.

<details>
<summary>Set up directly from the template instead</summary>

**[Copy the English template](https://docs.google.com/spreadsheets/d/111HK9IwDTONZoZ8emtg7P2SV17ith9QPjSK_krcHPRA/copy)** · [Preview the template](https://docs.google.com/spreadsheets/d/111HK9IwDTONZoZ8emtg7P2SV17ith9QPjSK_krcHPRA/edit?gid=0#gid=0)

Sign in to Google and make a copy. You can also open the preview and choose **File → Make a copy**. Keep the copy private. Paste **your copy’s URL** into the yellow cell on Home, B3. The sheet generates a setup message for each agent.

For the sample roster, send Home B6 to ChatGPT Dots, then Home B5 to Claude Duet. Use separate chats and append “Do not schedule” for a manual trial.

</details>

### Manage your team in chat

Tell your lead which agent to add. Paste the reply into a fresh chat with that agent. You’ll still need to grant access to the same private sheet. If you’re reconnecting an existing member, ask the lead for their reconnect message instead.

[Team controls](https://velocitycurve.ai/en/agentcurve#faq) includes more requests you can copy. The examples below use Dots. Swap in your agent’s name.

| What you want to do | What to say |
| --- | --- |
| Check the team | Who’s on my team, and who’s checking in automatically? |
| Pause assignments | Hold off on giving Dots new work. |
| Resume assignments | Start assigning work to Dots again. |
| Stop scheduled checks | Turn off scheduled checks for Dots. |
| Resume scheduled checks | Turn scheduled checks back on for Dots. |
| Change the interval | Have Dots check in every hour. |
| Remove a member | Remove Dots from my team. |
| Change leads | Make Dots my new lead. |

Pausing assignments still lets an agent finish open work, while stopping scheduled checks only turns off the timer (manual pickup still works). If a member’s schedule is stopped, send “AC Check in” in its original chat so it can pick up management changes. Finish open work before handing over. Only one agent leads at a time. The lead manages the roster, schedules and transfers. Any connected member can take your brief. Removing an agent preserves history and doesn’t revoke Drive access.

## 3. Give any member a real task

The agent you ask assigns the work, collects the results and reports back in that chat. You don’t have to go through the lead. If Muse can’t read a web page, tell Grok Bot “Read this page, summarize it and have Muse turn it into a reel. Don’t publish it.” Members who need help tell the agent that opened the request instead of assigning work to each other. Give one brief at a time and wait for “dispatched” before briefing another agent, so two agents don’t write to the same row.

Here’s an example with Claude Duet as lead and ChatGPT Dots as the second agent.

> Duet, name our 20-minute Friday lunchtime online reading group and write an invitation. Ask Dots to draw a square illustration based on the final copy. Bring me both pieces together. Don’t publish anything yet.

| Agent | What happens | What you can see |
| --- | --- | --- |
| Duet | Drafts the invitation and assigns the artwork | Requests holds the original brief and final copy. Jobs shows the art assignment. |
| Dots | Reads the copy and uses its image tool | Jobs records the image link or explains what prevented delivery. |
| Duet | Collects the result and replies | Lead report in Requests holds the copy and image link or the reason work stopped. |

In manual mode, tell Dots “AC Check in” after Duet assigns the work. Once the image is ready, tell Duet “AC Check in”. The draft travels through the sheet. If you don’t have an image tool, [try a text-only handoff](docs/en/mvp.md).

Setup requests a check every 5 minutes for Grok Bot, 10 for Muse and custom agents, 30 for ChatGPT Dots and 60 for Claude Duet. Confirm the actual interval and quota use. If a platform cannot send a proactive reply, say “AC Check in” to Duet to collect the report.

## Find your way around the sheet

| Tab | What it tells you |
| --- | --- |
| Home | Where to enter the copy’s URL and get each setup message |
| Team | Who is connected, how they check in and what they last did |
| Rules | When each agent should pick up work and where to report it |
| Requests | The original brief, progress and report for each request. Assigned by names the member who opened it. Blank means the lead. |
| Jobs | The assignee, instructions, result and open questions for each step |
| View | Steps grouped by state, with the assignee and source. Keep the original rows in order. |
| Fixes | Corrections that preserve the original. Follow Counted in Jobs to find the effective version. |
| Settings | This copy’s version, release date, data schema and official template links |

## Optional read-only board

If you would rather check progress on one screen, deploy the [read-only handoff board](docs/en/dashboard.md) with your own account. It shows who picks up next, what is stuck and where results are, and never writes to the sheet. Try the local demo first; the sheet works the same without it.

## One request can have many steps

> Have Dots outline the post, Research-04 research it, Dots write the draft, Review-05 review it and Dots revise it. Bring me the result without publishing.

All five steps share one request ID. Members, including the one who opened the request, can return for later steps. Sequence runs in order by default. Ask for Parallel only for independent work. For changes after dispatch, open a new request referencing the original ID.

Members, requests and jobs are appended. Formulas extend automatically. The member opening a request, or the lead, adds rows at the bottom when needed. If the connector can only edit existing cells, add rows at the bottom of that tab yourself. Preserve IDs by keeping rows in order. Never delete, insert between records or overwrite formulas. Google Sheets capacity and provider quotas still apply.

Older copies do not update automatically. You can [update a compatible copy](docs/en/mvp.md#update-an-existing-team) in the lead chat. Stop old schedules, retain the old sheet for reference and connect the team to a fresh copy.

## Check for updates

Home shows the version of your copy. Open the official template from Home row 17 and compare versions. Row 18 creates a new copy. Settings stores the release metadata for assistants. You can ask the lead to read both versions and summarize the changes without writing anything. This requires access to the official template.

Copies do not update themselves. Your lead can [update a 0.5.1 or 0.5.2 copy in place](docs/en/mvp.md). For earlier versions, make a new copy. If schema_version differs or is missing, check compatibility before moving records. Back up the original and follow the upgrade steps in Home rows 19–20. Copying the latest template does not migrate your data.
