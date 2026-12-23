# AgentCurve for GitHub

**English** · [繁體中文](README.zh-TW.md)

**Give any connected assistant the brief. Let the AI tools you already pay for work together.**

The record lives in your own private GitHub repository. Each assistant picks up the same request, reads the previous step’s work and Git keeps the history of every handoff. No server to run and no API key needed for the template.

## Platform requirements and connectors

US accounts · Official documentation checked December 21, 2026. Plan eligibility varies by region and organization. An administrator may need to enable the app. Before paying for a plan, confirm the exact actions available in your chat.

| Agent | Plan or eligibility | How to read and write |
| --- | --- | --- |
| [Claude Duet](https://support.claude.com/en/articles/17631495-get-started-with-claude-duet) | Pro, Max, Ultra or enabled Team. Enterprise requires beta access. | For a writable checkout, use [Claude Code](https://code.claude.com/docs/en/setup) with Git permissions. Direct pushes from Duet are unverified. |
| [ChatGPT Dots](https://help.openai.com/en/articles/20001530-getting-started-with-your-dot) | Eligible Plus or Pro accounts and supported workspaces | The [GitHub app in chat](https://help.openai.com/en/articles/11145903-connecting-github-to-chatgpt) is read-only. Use [Codex](https://help.openai.com/en/articles/11369540-using-codex-with-your-chatgpt-plan) with a writable checkout. Local Codex access includes Free and Go. |
| [Gemini web app](https://support.google.com/gemini/answer/16176929?hl=en) | Eligible account with GitHub import | Imports are snapshots. Write access and a minimum plan for live handoffs are unverified. |
| Grok Bot or Meta Muse | Minimum plan unverified | Read and write access to the same branch is unverified. |

**Scheduling.** The starter uses manual checks. Each agent needs Python 3, the latest files and permission to save changes to the same branch. Verify that the other agent can see a test commit in a disposable private repo. A separate coding tool needs its own setup message and access. Connecting it does not automatically give a chat write access.

## 1. Create a private repository

Copy the contents of this folder, including .gitignore, into a fresh private repository and confirm GitHub shows Private. Start with two agents: **Duet** (lead) and **Dots** (worker). **Muse** stays in `agents/roster.json` as an optional worker you can connect later.

## 2. Connect your assistants

Give each assistant read and write access to the same private repository, then paste its [setup message](prompts/en/setup.md) into its dedicated chat. They can be different platforms or separate chats on one platform.

## 3. Delegate

> Duet, have Dots give our Friday lunchtime reading group a new name and draft the copy for a one-page site, then bring me the result. Keep the date and sign-up link undecided. Drafts only, do not publish.

Say “AC Check in” to Dots, then Duet to collect. If you also connect optional member Muse, ask Duet to add a review step with Muse keeping that exact name, then check in Dots, Muse and Duet in turn. See the [quick start](docs/en/quick-start.md) for a full first run.

You don’t have to go through the lead. Ask Dots in its own chat and Dots opens the request, assigns the steps, collects the results and reports back there. The lead is the default contact and takes over only when an opener is no longer connected or you ask.

## Follow progress

Ask the assistant you gave the brief to. Or open the repository: requests/ holds requests, outputs/ each member’s deliveries and reports/ the final reports. States match the Drive edition, such as Ready, Waiting, Returned, Blocked and Done.

## What is supported

| | What |
| --- | --- |
| Tested offline | Dispatch, check-in, delivery, blocking and closing. Read and write grants, path and symlink refusal, no overwrites, the change check against a trusted roster, the legacy roster, and an end-to-end run in an independent copy. The [Agent Collaboration Protocol cases](protocol/cases.json) also pass in Drive. |
| Optional, untested | Native platform schedules, GitHub connectors and the [GitHub Actions example](docs/en/wake.md). |
| Not supported | Waking an existing chat window, verifying who acted, and read isolation inside one repository. Use [GitHub permissions](docs/en/permissions.md) for that. |

## Advanced

- [Requests and handoffs](docs/en/requests.md): members, takeovers, roles, commands and working without the tool
- [Permissions](docs/en/permissions.md): what the tools limit and what only GitHub can
- [Wake-up options](docs/en/wake.md): manual, platform schedules and optional Actions
- [Round-by-round relay](docs/en/relay.md): start each step yourself and review every round
- [Set up a private team](docs/en/setup.md), [sync and review](docs/en/workflows.md), [workspace design](docs/en/architecture.md)

## Checks and security

Assistants run `scripts/ac.py` with Python 3.9 or later. Maintainers can run `python3 -B scripts/check.py` to validate the roster, requests and links, and `python3 -B -m unittest discover tests` for the tests. Roster grants limit only what goes through the tools. They cannot replace GitHub account permissions or prove who acted. Only invite trusted members who may see the whole workspace. See [Security](SECURITY.md).

[Feedback](CONTRIBUTING.md) · [MIT license](LICENSE)
