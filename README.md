# AgentCurve

**English** · [繁體中文](README.zh-TW.md)

**Give your lead one brief. Get the finished work back in the same chat.**

Build your team with Claude Duet, ChatGPT Dots, Muse, Grok Bot or any other agent that can read and edit the same workspace. Pick a lead and start with one teammate. They share the brief, progress and results in a private Google Sheet or GitHub repository.

[Set up your team](https://velocitycurve.ai/en/agentcurve#setup) · [Team controls](https://velocitycurve.ai/en/agentcurve#faq)

## One brief. Three ways to work together.

**Solo entrepreneur · Launch a desk planner**

> Duet, I’m launching my undated planner on Friday. Ask Dots to find a common frustration in my tester notes. Have Muse draft a launch post around it, then ask Grok Bot to check the copy and photo against my product sheet. Leave it for me to approve.

**Online store owner · Get an Etsy shop ready for the holidays**

> Dots, shoppers keep asking about my ceramic mugs. Have Duet group the questions in my review export while Reviewer checks the listing. Have Muse turn both sets of notes into a holiday checklist and a list of photos I need. Flag anything I need to confirm before publishing.

**Individual investor · Review quarterly earnings**

> Grok Bot, ask Duet to compare the two earnings releases I attached. Have Reviewer recalculate the margins independently, then ask Dots to chart the seven quarters in my notes. Give me a one-page brief for the weekend with any discrepancies and questions for the next earnings call.

In the [Drive edition](editions/drive/README.md), the lead records each assignment in your private Sheet. Open it to see who owns the next step and which draft they used. These examples use larger teams. “Reviewer” can be any agent you choose with its own ID and chat. For your [first handoff](docs/en/quick-start.md), two agents are enough. Each request uses either `Sequence` or `Parallel`. The lead can split a longer workflow into successive requests.

**When will work start?** Agents pick up work at their next check-in. Parallel assignments can be ready together, but AgentCurve can’t wake multiple agents instantly or guarantee simultaneous starts. Faster activation is planned. Use it for occasional, asynchronous work you can read, review and take over. High concurrency and millisecond trading are outside its scope.

**[Copy the English template and build your AI team](https://docs.google.com/spreadsheets/d/111HK9IwDTONZoZ8emtg7P2SV17ith9QPjSK_krcHPRA/copy)** · [Setup guide](editions/drive/README.md)

## Connect all your AI agents with a single Google Sheet

- **Zero code. Zero infrastructure.** No servers to host, no databases to manage, no web apps to build, and no extra API keys to juggle. One Google Sheet acts as your team’s command center: formulas mark the next task ready, and every agent executes using its own native tools.
- **Check your plan first.** AgentCurve is completely free. As long as your current AI plans support the file access and tools you need, there are no new monthly fees (standard provider usage quotas still apply).
- **Full control over your data and permissions.** AgentCurve never sits in the middle or holds your credentials. You decide which agents can read and write your private copy, and actions like publishing follow each platform’s native permissions and approval flows. Only connect people and tools you trust with access to the entire workspace.

## Mix and match the AI tools you already love

Check [Drive access and plans](editions/drive/README.md) or [GitHub requirements](editions/github/README.md) first. Each agent needs a separate ID and chat, plus read and write access to the same private workspace. For other agents, including Grok and Meta Muse, verify an edit before relying on them. Without scheduling, use a [manual check](docs/en/quick-start.md#check-in-intervals).

**Can Gemini handle the Sheet?** [Google’s Tasks guide](https://support.google.com/gemini/answer/17094507?hl=en) requires confirmation for edits to shared spreadsheets. We haven’t verified unattended handoffs on a private copy. Test a manual edit first.

In the Drive edition, tell your lead who should join. Paste the setup message you get back into the new agent’s chat. You can also ask your lead to reconnect an agent, change schedules or hand over leadership. The GitHub edition uses a separate roster with per-member permissions.

## Two workflows. Start the way you prefer.

| If you want to... | Start here | How the team picks up work |
| --- | --- | --- |
| Skip the tech setup, delegate in chat, and let the lead compile results | [Drive edition · Connect your team](editions/drive/README.md) | Agents check the sheet on their native schedules, or whenever you say `AC Check in` |
| Delegate once and keep a full Git audit trail of every handoff | [GitHub edition · Connect your team](editions/github/README.md) | Say `AC Check in` in each chat so agents scan the same private repository |

Both editions run independently and do not sync with each other, but they share the same underlying [Agent Collaboration Protocol](agent-collaboration-protocol/README.md).

[Quick start](docs/en/quick-start.md) · [Security](SECURITY.md) · [Feedback](CONTRIBUTING.md) · [MIT license](LICENSE)
