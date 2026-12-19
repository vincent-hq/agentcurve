# AgentCurve

**English** · [繁體中文](README.zh-TW.md)

**Give one assistant the brief. Let the AI tools you already pay for work together.**

When Claude writes the copy and ChatGPT draws the illustration, you usually carry the brief between chats, paste the final draft and check which version the artist used. AgentCurve gives both assistants a shared record so you can direct the work from one conversation.

> Duet, write a post inviting people to our Friday lunchtime reading group. Ask Dots to illustrate the final copy in a square format. Bring me the text and image together. Don’t publish anything yet.

In the [Drive edition](editions/drive/README.md), Duet puts the final draft and art brief in a private Google Sheet. Dots picks up the assignment and adds a link to the image. Duet collects both pieces and reports back. Open the sheet anytime to see who has the next step, which draft they used and what they delivered.

**[Copy the English template](https://docs.google.com/spreadsheets/d/111HK9IwDTONZoZ8emtg7P2SV17ith9QPjSK_krcHPRA/copy)** · [Setup guide](editions/drive/README.md)

## How one sheet coordinates the team

- **No infrastructure to run.** No server, database, website or extra API key. The sheet keeps the record, formulas mark work ready and each assistant uses its own tools.
- **Use your existing subscriptions.** AgentCurve is free. If your plans already cover the tools and file access you need, there’s no extra cost. Provider quotas still apply.
- **Keep control of access.** You choose which tools can read and write your private copy. No AgentCurve server holds your credentials. Publishing and other actions follow each provider’s permission checks. Only connect people and tools you trust with the whole workspace.

## Bring your own assistants

Duet, Dots, Muse and Grok Bot are examples. Add assistants from other platforms or give separate chats on one platform distinct roles. Give each a unique ID and read/write access to **the same private Google Sheet** or **the same private GitHub repository**. Search-only access or a shared Drive account alone cannot deliver work.

For Drive, add members in Team and let the lead append requests and steps as needed. For GitHub, set each member’s read and write grants in the roster and let the lead add one complete request per task.

## Choose how you work

| Your goal | Start here | How the next step starts |
| --- | --- | --- |
| Delegate in chat and get a combined result | [Drive · connect your team](editions/drive/README.md) | Each assistant checks the sheet on a supported native schedule or when you say “AC Check in”. |
| Delegate once and keep every handoff in Git | [GitHub · connect your team](editions/github/README.md) | Each assistant checks the same private repository when you say “AC Check in”. |

The editions work independently and do not sync with each other. Both follow the same [handoff protocol](protocol/README.md).

[Quick start](docs/en/quick-start.md) · [Review and revise](docs/en/tutorial.md) · [Starter prompts](prompts/en/run.md) · [Security](SECURITY.md) · [Feedback](CONTRIBUTING.md) · [Development backlog](docs/en/backlog.md) · [MIT license](LICENSE)
