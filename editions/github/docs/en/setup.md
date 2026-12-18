# Set up a private team

Copy the contents of editions/github into a fresh private repository. Verify the remote and its Private label. Use fictional data until verified. Give a trusted assistant this prompt.

> Read AGENTS.md and SETUP.md. Ask one question at a time about my first task, tools, language, time zone and constraints. Propose roles and show the files you would change. Wait for confirmation before editing. Do not request credentials, commit or push.

Set language to en for English work. Keep sync local initially. Confirm the proposed changes to config/owner.json, USER.md, pm/priorities.md and agents/roster.json. Give each role a unique lowercase ID and an exclusive output path. Prepare tasks/workshop/r1/brief.md from the brief template and run `python3 -B scripts/check.py`. Review the brief before [starting the planner](../../prompts/en/run.md).
