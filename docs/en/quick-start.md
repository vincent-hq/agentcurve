# Try your first handoff

Both editions let you delegate in chat. Choose Drive for a private sheet or GitHub to keep every handoff in a private repository.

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
2. Give the Duet, Dots and Muse chats read and write access and paste each [setup message](../../editions/github/prompts/en/setup.md) once.
3. Tell Duet:

   > Have Dots name our Friday lunchtime reading group and draft one-page site copy, then have Muse review it and keep the same name, and bring me the result. Leave the date and sign-up link open.

   Say “AC Check in” to Dots, Muse and Duet in turn. If Muse’s reviewed copy keeps the name Dots chose, it worked. See the [GitHub quick start](../../editions/github/docs/en/quick-start.md).

## Check-in intervals

A member sees a new handoff only when it checks in. Under normal conditions, each agent picks up its assignment at the next scheduled check. Platform delays, usage limits, and service availability can affect how long it actually takes. In a sequence every step waits once, so with hourly check-ins a four-step request can take four to five hours from dispatch to the lead's report. To speed up one step, say “AC Check in” to that member.

AgentCurve members need to be agents that can schedule themselves and read and write the sheet or repository. Each agent sets its own shortest interval and changes it often. The table shows when each figure was checked. Your agent's own schedule settings are the final word.

| Agent | Shortest interval | Checked on |
| --- | --- | --- |
| Muse | 10 minutes | 2026-12-18 |
| ChatGPT Dots | 30 minutes | 2026-12-18 |
| Claude Duet | 1 hour | 2026-12-18 |
| Grok Bot | 5 minutes | 2026-12-19 |
| Claude Code cloud scheduled tasks | 1 hour | 2026-12-19 |

Verify again after agent updates.

Every scheduled run opens a new conversation, rereads the rules and the whole sheet, and runs the agent again. It spends tokens and plan quota even when there is no new work. Shorter intervals react faster but cost more, and Grok Help warns that a short interval can use a week of usage in a day. Match the interval to how urgent the work is, pause schedules when no request is in progress, and say “AC Check in” when you need a member.

Plain chat apps such as ChatGPT, Claude, Gemini and Grok are not listed. Their schedules usually just post a reply at a set time, hourly or daily at best, and steady sheet access is untested. Don't use them as members for now.

Drive setup uses the intervals above for the four preset agents. Other agents start at ten minutes. If scheduling is unavailable, use Manual. Before relying on a schedule, confirm on a fictional copy that the member checks in on time and updates its Team D cell.

Faster delivery, such as waking the next member as soon as a handoff completes, is planned for a future update.

Once you see the last step’s result and the lead’s report, the handoff across agents works and setup is done.
