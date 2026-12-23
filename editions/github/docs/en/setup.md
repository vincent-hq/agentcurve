# Set up a private team

Copy the contents of editions/github into a fresh private repository. Verify the remote and its Private label. Use fictional data until verified. Give a trusted assistant this prompt.

> Read AGENTS.md and SETUP.md. Ask one question at a time about my first task, tools, language, time zone and constraints. Propose roles and show the files you would change. Wait for confirmation before editing. Do not request credentials, commit or push.

Set language to en for English work. Keep sync local initially. Confirm the proposed changes to config/owner.json, USER.md, pm/priorities.md and agents/roster.json. Give each role a unique lowercase ID and an exclusive output path. Keep one lead and set each member’s duty, pickup, can_read and can_write to match what its tool can really do. Use the observer duty for read-only members. See [Permissions](permissions.md). Run `python3 -B scripts/check.py`. Only if you choose the [round-by-round relay](relay.md), prepare tasks/workshop/r1/brief.md from the brief template and review it before [starting the first role](../../prompts/en/run.md).

To delegate to any connected member, paste the setup messages from [Requests and handoffs](requests.md) into each chat and try one fictional request with manual check-ins. Do not create schedules, enable Actions or change remote settings.
