# AgentCurve for GitHub

**English** · [繁體中文](README.zh-TW.md)

**Give one assistant the brief. Let the AI tools you already pay for work together.**

The record lives in your own private GitHub repository. Each assistant picks up the same request, reads the previous step’s work and Git keeps the history of every handoff. No server to run and no API key needed for the template.

## 1. Create a private repository

Copy the contents of this folder, including .gitignore, into a fresh private repository and confirm GitHub shows Private. The default team is Duet, the lead, with two workers, Dots and Muse.

## 2. Connect your assistants

Give each assistant read and write access to the same private repository, then paste its [setup message](prompts/en/setup.md) into its dedicated chat. They can be different platforms or separate chats on one platform.

## 3. Delegate

> Duet, have Dots give our Friday lunchtime reading group a new name and draft the copy for a one-page site, then have Muse review it and keep that exact name, and bring me the result. Keep the date and sign-up link undecided. Drafts only, do not publish.

Say “AC Check in” to Dots, then Muse, then Duet to collect. That’s it. See the [quick start](docs/en/quick-start.md) for a full first run.

## Follow progress

Ask Duet. Or open the repository: requests/ holds requests, outputs/ each member’s deliveries and reports/ the lead’s reports. States match the Drive edition, such as Ready, Waiting, Returned, Blocked and Done.

## What is supported

| | What |
| --- | --- |
| Tested offline | Dispatch, check-in, delivery, blocking and closing. Read and write grants, path and symlink refusal, no overwrites, the change check against a trusted roster, the legacy roster, and an end-to-end run in an independent copy. The [Agent Collaboration Protocol cases](protocol/cases.json) also pass in Drive. |
| Optional, untested | Native platform schedules, GitHub connectors and the [GitHub Actions example](docs/en/wake.md). |
| Not supported | Waking an existing chat window, verifying who acted, and read isolation inside one repository. Use [GitHub permissions](docs/en/permissions.md) for that. |

## Advanced

- [Requests and handoffs](docs/en/requests.md): members, roles, commands and working without the tool
- [Permissions](docs/en/permissions.md): what the tools limit and what only GitHub can
- [Wake-up options](docs/en/wake.md): manual, platform schedules and optional Actions
- [Round-by-round relay](docs/en/relay.md): start each step yourself and review every round
- [Set up a private team](docs/en/setup.md), [sync and review](docs/en/workflows.md), [workspace design](docs/en/architecture.md)

## Checks and security

Assistants run `scripts/ac.py` with Python 3.9 or later. Maintainers can run `python3 -B scripts/check.py` to validate the roster, requests and links, and `python3 -B -m unittest discover tests` for the tests. Roster grants limit only what goes through the tools. They cannot replace GitHub account permissions or prove who acted. Only invite trusted members who may see the whole workspace. See [Security](SECURITY.md).

[Feedback](CONTRIBUTING.md) · [MIT license](LICENSE)
