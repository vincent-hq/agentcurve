# Try your first handoff

Both editions let you delegate in chat. Choose Drive for a private sheet or GitHub to keep every handoff in a private repository.

## Google Drive

1. [Copy the English template](https://docs.google.com/spreadsheets/d/111HK9IwDTONZoZ8emtg7P2SV17ith9QPjSK_krcHPRA/copy). Keep your copy private and paste its URL into Home B3. See the [Drive guide](../../editions/drive/README.md) for details.
2. Send the full text of B6 to Dots and B5 to Duet in dedicated chats. Append “Do not schedule” to both. Look for Manual in both Team rows.
3. Give Duet the [reading group request](../../prompts/en/run.md). Say “AC Check in” to Dots, then to Duet after Dots finishes. Both lines of the announcement should refer to the same event.

## GitHub

1. Copy editions/github into a fresh private repository and confirm it shows Private.
2. Give the Duet, Dots and Muse chats read and write access and paste each [setup message](../../editions/github/prompts/en/setup.md) once.
3. Give Duet the [GitHub request](../../prompts/en/run.md), then say “AC Check in” to Dots, Muse and Duet in turn. Check that Muse kept the event name Dots chose. See the [GitHub quick start](../../editions/github/docs/en/quick-start.md).

## Check-in intervals

A member sees a new handoff only when it checks in. The interval is the longest a step can wait before someone picks it up, and how long the lead waits for the latest results. In a sequence every step waits once, so with hourly check-ins a four-step request can take four to five hours from dispatch to the lead's report. To speed up one step, say “AC Check in” to that member.

AgentCurve members need to be agents that can schedule themselves and read and write the sheet or repository. Each agent sets its own shortest interval and changes it often. The table shows when each figure was checked. Your agent's own schedule settings are the final word.

| Agent | Shortest interval | Checked on |
| --- | --- | --- |
| Muse | 10 minutes | 2026-12-18 |
| ChatGPT Dots | 30 minutes | 2026-12-18 |
| Claude Duet | 1 hour | 2026-12-18 |
| Grok Bot | 5 minutes | 2026-12-19 |
| Claude Code cloud scheduled tasks | 1 hour | 2026-12-19 |

Verify again after agent updates. Shorter intervals react faster but every check-in uses quota. Grok Help warns that a short interval can use a week of usage in a day.

Plain chat apps such as ChatGPT, Claude, Gemini and Grok are not listed. Their schedules usually just post a reply at a set time, hourly or daily at best, and steady sheet access is untested. Don't use them as members for now.

The template's setup prompts ask for a check every ten minutes. Where an agent cannot do that, it uses its shortest allowed interval. Before relying on a schedule, confirm on a fictional copy that the member checks in on time and updates its Team D cell.

Faster delivery, such as waking the next member as soon as a handoff completes, is planned for a future update.

Next, [review the draft and request changes](tutorial.md).
