# Permissions

AgentCurve has two layers of control. Keep them apart when you decide who sees what.

## What the roster and tools enforce

Each member has `can_read` and `can_write` patterns in the [roster](../../agents/roster.json). Anything not listed is refused. `*` never crosses a folder. On top of the grants, `scripts/ac.py` applies the protocol:

- A worker sees only requests it opened or that assign it a job, plus the earlier deliveries a Sequence job needs. It adds `outputs/<own ID>/<job ID>.json` once for a Ready job.
- A connected worker or the lead can open a request when its grants allow it. It then needs to write `requests/*.json` and `reports/*.json` and read the request and every delivery it collects. The default roster includes these grants, plus reading `reports/*.json`. A refused command names the missing grant.
- Only the opener closes its request. The lead sees all requests it may read, but closes another member's only as a recorded [takeover](requests.md#who-opens-and-who-collects). Nobody can write another member's outputs.
- The owner manages the roster, settings, scripts, rules, workflows and acceptance. `scripts/check.py` rejects grants on those paths, grants to another member's outputs, a lead writing legacy `tasks/` outputs and a second lead.
- Paths containing `..`, absolute paths and symbolic links are refused. A delivery or report is never overwritten.
- Tools refuse to run while the roster or settings have uncommitted changes. `verify-change --base REF` judges a change with the roster at the trusted base, so a change cannot approve itself by adding grants. Only additions of assigned files pass. Edits to history and owner-managed files are refused for everyone except the owner.
- An `observer` duty gives read-only access. See the [example team](../../examples/team/roster.json).

These limits apply only to work done through the tools. To compute progress the tools read every request and delivery, then show each member only what it is granted. Command-line IDs, file names and commit prefixes cannot prove who acted. Members who share a credential are a single identity to GitHub.

**The tradeoff.** To let any member open requests, the default roster grants every worker the whole `requests/`, `outputs/` and `reports/` folders. The commands still show a worker only the requests it opened or works on, but that is a display limit in the tool, not isolation: the grants no longer narrow it further. To keep a member from opening requests, remove `requests/*.json` and `reports/*.json` from its `can_write`, and `reports/*.json` from its `can_read`. A roster without these grants keeps working, and only the lead can open requests.

## What GitHub enforces

Repository permissions decide what each account can see. Anyone with read access sees every file and the full history. For real read isolation, use separate private repositories and credentials, and pass only reviewed content between them.

To control merging you can optionally:

- give automated members their own GitHub App or machine account instead of your personal token, with access to one repository only;
- protect the main branch, require pull requests and make `python3 -B scripts/check.py` a required check;
- add a CODEOWNERS file that makes you the reviewer of `agents/`, `config/`, `scripts/`, `AGENTS.md` and `.github/`.

```text
# Example .github/CODEOWNERS (not included in the template)
/agents/   @your-account
/config/   @your-account
/scripts/  @your-account
/AGENTS.md @your-account
/.github/  @your-account
```

Path filters in a workflow only decide when it runs. They do not restrict what it can read or write. The template changes none of these settings. Apply them yourself in the repository settings.
