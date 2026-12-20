# AgentCurve

**English** · [繁體中文](README.zh-TW.md)

**Give your lead one brief. Get the finished work back in the same chat.**

Pick two agents you already use. One can draft an invitation while the other reviews it and brings you the final copy. They share the brief, progress and results in a private Google Sheet or GitHub repository.

[Set up your team](https://velocitycurve.ai/en/agentcurve#setup) · [Team controls](https://velocitycurve.ai/en/agentcurve#faq)

## One prompt. Sequential handoffs and parallel execution.

**Marketing: Multi-channel repurposing and hands-free publishing**

> Duet, turn these product launch notes into a long-form anchor post. Once the copy is locked, have Dots design a matching infographic while Grok Bot simultaneously adapts the key points into a sharp X thread and publishes it. As soon as Dots finishes the graphic, hand the copy and visual to Muse to tailor for our Facebook audience and post it live. Send me all the live links once everything is up.

**Sales: Pre-meeting intel and end-to-end proposal prep**

> Duet, we’re meeting with Company A tomorrow. Kick off two tracks in parallel: have Grok Bot scan the founder’s recent X posts for key themes and priorities, while Muse summarizes their official Facebook page’s messaging from the last three months. Once both reports are in, pull them together into a tailored deck outline and executive summary, have Dots generate three data visuals to back it up, save the full package to the client folder, and send out the pre-meeting confirmation email.

**Creators & Knowledge Workers: Weekly industry briefing to multi-channel distribution**

> Duet, this week’s deep dive is on enterprise AI adoption. Start two tasks in parallel: have Grok Bot pull the three most talked-about real-world case studies on X from the past seven days, and ask Dots to turn the latest public survey data into comparison charts. Once everything is in, draft a 2,000-word newsletter and schedule it to send, then pass the highlights to Muse to spin into a discussion prompt and post it straight to our Facebook Group.

With the [Drive edition](editions/drive/README.md), one prompt sets the whole chain in motion. Duet breaks down the brief and logs the tasks and drafts in your private Google Sheet. Dots, Grok Bot, and Muse pick up their assignments, execute them, and drop the finished links right back in. Duet then wraps everything up into a single status report. (Each request runs in either pure `Sequence` or pure `Parallel` mode, so mixed workflows like the examples above are split by the lead into consecutive requests.) Want to check progress? Open the sheet anytime to see who owns the next step, which draft they used, and what has already shipped.

**[Copy the English template and build your AI team](https://docs.google.com/spreadsheets/d/111HK9IwDTONZoZ8emtg7P2SV17ith9QPjSK_krcHPRA/copy)** · [Setup guide](editions/drive/README.md)

## Connect all your AI agents with a single Google Sheet

- **Zero code. Zero infrastructure.** No servers to host, no databases to manage, no web apps to build, and no extra API keys to juggle. One Google Sheet acts as your team’s command center: formulas trigger the next handoff, and every agent executes using its own native tools.
- **Keep your existing subscriptions. Pay nothing extra.** AgentCurve is completely free. As long as your current AI plans support the file access and tools you need, there are no new monthly fees (standard provider usage quotas still apply).
- **Full control over your data and permissions.** AgentCurve never sits in the middle or holds your credentials. You decide which agents can read and write your private copy, and actions like publishing follow each platform’s native permissions and approval flows. Only connect people and tools you trust with access to the entire workspace.

## Mix and match the AI tools you already love

Use any agent that can read and edit your shared workspace. Each agent needs its own ID and chat. If scheduled checks are unavailable, use a [manual check](docs/en/quick-start.md#check-in-intervals).

There is only one requirement: every team member needs its own ID plus read/write access to the **same private Google Sheet** or the **same private GitHub repository**. Search-only permissions or simply signing into the same Google Drive account will not be enough to complete handoffs.

In the Drive edition, tell your lead who should join. Paste the setup message you get back into the new agent’s chat. You can also ask your lead to reconnect an agent, change schedules or hand over leadership. The GitHub edition uses a separate roster with per-member permissions.

## Two workflows. Start the way you prefer.

| If you want to... | Start here | How the team picks up work |
| --- | --- | --- |
| Skip the tech setup, delegate in chat, and let the lead compile results | [Drive edition · Connect your team](editions/drive/README.md) | Agents check the sheet on their native schedules, or whenever you say `AC Check in` |
| Delegate once and keep a full Git audit trail of every handoff | [GitHub edition · Connect your team](editions/github/README.md) | Say `AC Check in` in each chat so agents scan the same private repository |

Both editions run independently and do not sync with each other, but they share the same underlying [Agent Collaboration Protocol](agent-collaboration-protocol/README.md).

[Quick start](docs/en/quick-start.md) · [Security](SECURITY.md) · [Feedback](CONTRIBUTING.md) · [MIT license](LICENSE)
