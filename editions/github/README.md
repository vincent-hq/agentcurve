# AgentCurve for GitHub

**English** · [繁體中文](README.zh-TW.md)

Give two assistants access to one folder. The planner writes a workshop agenda. The writer reads it and turns it into an invitation. You start each step and decide whether to accept the work.

[Try it locally](docs/en/quick-start.md) · [Create a private team](docs/en/setup.md) · [Start a role](prompts/en/run.md)

## Delegate once to a lead

Once you trust the relay, let a lead do the dispatching. Tell the lead what you need. It writes one complete request in requests/. Each worker reads only its own job and the earlier work it needs, then adds its delivery to outputs/. The lead collects everything and replies in your chat. States and fields match the Drive edition. See [Requests and handoffs](docs/en/requests.md).

| | What |
| --- | --- |
| Tested offline | Dispatch, check-in, delivery, blocking and closing with `scripts/ac.py`. Read and write grants, path and symlink refusal, no overwrites, the change check against a trusted roster, the legacy roster, and an end-to-end run in an independent copy. The [shared cases](protocol/cases.json) also pass in Drive. |
| Optional, untested | Native platform schedules, GitHub connectors and the [GitHub Actions example](docs/en/wake.md). |
| Not supported | Waking an existing chat window, verifying who acted, and read isolation inside one repository. Use [GitHub permissions](docs/en/permissions.md) for that. |

## How it works

Use the directory containing this README as the workspace root. For real work, copy its contents, including .gitignore, into a fresh private repository. The template needs no API keys or background service.

| File | Purpose |
| --- | --- |
| [Owner settings](config/owner.json) and [roster](agents/roster.json) | Set language, time zone and distinct output paths. |
| [Brief](templates/brief.md) and [delivery](templates/delivery.md) | Keep the request, constraints, sources and open questions together. |
| [Review](templates/review.md) and [feedback](knowledge/feedback.md) | Record decisions and reusable lessons. |

The starter files and role templates use Traditional Chinese. The English prompts request English deliverables. See [workspace design](docs/en/architecture.md) and [sync and review](docs/en/workflows.md).

## Add more assistants

Any assistant with read/write access to the same private repository or working directory can participate. The planner and writer are examples. Append an object like this reviewer to the [roster](agents/roster.json) array. Give each assistant a unique lowercase ID and distinct output paths.

```json
{"id":"reviewer","role":"reviewer","platform":"custom","can_write":["tasks/*/r*/03-notes.md"]}
```

In brief.md, have the reviewer read the first two outputs and deliver 03-notes.md. To bring the writer back, add `tasks/*/r*/04-revision.md` to the writer’s can_write list. Run `python3 -B scripts/check.py` to validate the roster. Start each step yourself and sync the same branch between devices. To take part in requests, a member also needs `duty`, `pickup`, `can_read` and `outputs/<ID>/*.json` in `can_write`, as in the [example team](examples/team/roster.json).

## Verify a clean copy

With Python 3.9 or later, run these commands before adding private work. Omit `--public` once you have real tasks.

```sh
python3 -B scripts/check.py --public
python3 -B -m unittest discover tests
```

The roster’s grants limit only what goes through the tools. They cannot stop an account with repository access or prove who acted. Check each tool’s permissions before sharing files, and see [Permissions](docs/en/permissions.md).

[Security](SECURITY.md) · [Feedback](CONTRIBUTING.md) · [MIT license](LICENSE)
