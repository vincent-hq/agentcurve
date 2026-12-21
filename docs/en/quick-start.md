# Try your first handoff

Both editions let you delegate in chat. Choose Drive for a private sheet or GitHub to keep every handoff in a private repository.

For a first run, use Claude (Duet) as lead and ChatGPT (Dots) as worker. Check [Drive](../../editions/drive/README.md) or [GitHub](../../editions/github/README.md) permissions first. You can run both steps manually.

## Google Drive

[Set up your team](https://velocitycurve.ai/en/agentcurve#setup) with two agents. Pick the one you usually talk to first. That agent will lead. Make a private copy and paste its URL back into the wizard. Use a fresh chat for each agent and each copy. To change your roster or reconnect an agent later, open [Team controls](https://velocitycurve.ai/en/agentcurve#faq).

### Manual setup without the wizard

1. [Copy the English template](https://docs.google.com/spreadsheets/d/111HK9IwDTONZoZ8emtg7P2SV17ith9QPjSK_krcHPRA/copy). Keep your copy private and paste its URL into Home B3. See the [Drive guide](../../editions/drive/README.md) for details.
2. Send the full text of B6 to Dots and B5 to Duet in dedicated chats. Append “Do not schedule” to both. Look for Manual in both Team rows.
3. Tell Duet:

   > Ask Dots to name a 20-minute Friday lunchtime online reading group and write an invitation. Keep the name in a two-line reply to me.

   Say “AC Check in” to Dots, then to Duet. If the two lines use the name Dots chose, it worked.

## GitHub

1. Copy editions/github into a fresh private repository and confirm it shows Private.
2. Give the Duet and Dots chats read and write access and paste each [setup message](../../editions/github/prompts/en/setup.md) once.
3. Tell Duet:

   > Have Dots name our Friday lunchtime reading group and draft one-page site copy, then review the draft yourself and bring me the result. Leave the date and sign-up link open.

   Say “AC Check in” to Dots and then Duet. If Duet’s reply keeps the name Dots chose, it worked. See the [GitHub quick start](../../editions/github/docs/en/quick-start.md).

## Check-in intervals

A member sees a new handoff only when it checks in. Under normal conditions, each agent picks up its assignment at the next scheduled check. Platform delays, usage limits, and service availability can affect how long it actually takes. In a sequence every step waits once, so with hourly check-ins a four-step request can take four to five hours from dispatch to the lead's report. To speed up one step, say “AC Check in” to that member.

Scheduling is optional. Confirm that a scheduled run can still read and write the workspace before depending on it. Each agent sets its own shortest interval and changes it often. The table shows when each figure was checked. Your agent's own schedule settings are the final word.

| Agent | Shortest interval | Checked on |
| --- | --- | --- |
| Muse | 10 minutes | 2026-12-18 |
| ChatGPT Dots | 30 minutes | 2026-12-18 |
| Claude Duet | 1 hour | 2026-12-18 |
| Grok Bot | 5 minutes | 2026-12-19 |
| Claude Code cloud scheduled tasks | 1 hour | 2026-12-19 |

Verify again after agent updates.

A scheduled run may open a new conversation, reread the rules and the whole sheet, and run the agent again. It spends tokens and plan quota even when there is no new work. Shorter intervals react faster but cost more, and Grok Help warns that a short interval can use a week of usage in a day. Match the interval to how urgent the work is, pause schedules when no request is in progress, and say “AC Check in” when you need a member.

A scheduled chat reply alone cannot complete a handoff. For [Gemini Tasks](https://support.google.com/gemini/answer/17094507?hl=en), shared spreadsheet edits require confirmation. Test your exact agent and connection before enabling scheduled checks.

Drive setup uses the intervals above for the four preset agents. Other agents start at ten minutes. If scheduling is unavailable, use Manual. Before relying on a schedule, confirm on a fictional copy that the member checks in on time and updates its Team D cell.

Parallel assignments can become ready together. AgentCurve cannot immediately wake multiple agents or guarantee a simultaneous start. Faster activation is planned.

Once you see the last step’s result and the lead’s report, the handoff across agents works and setup is done.
