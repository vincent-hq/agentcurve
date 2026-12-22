# AgentCurve maintenance rules

- The repository root holds shared navigation, the license and locale files. Each edition must still work when copied on its own. editions/github/AGENTS.md applies to users' private team copies.
- README.md is English and README.zh-TW.md is Traditional Chinese. Keep same-named topics in docs and prompts in sync across locales. Don't offer Japanese until it is complete. Keep field names, states and IDs in English.
- Use fictional data only. Before committing, check every file's diff, links, author email, sensitive information and generated artifacts. Never commit private workspaces or credentials. Write commit messages and pull requests in English.
- Build and recalculate the tests as the [Drive maintainer guide](editions/drive/docs/en/maintainers.md) describes. In editions/github run `python3 -B scripts/check.py --public` and `python3 -B -m unittest discover tests`. After changing the protocol, run `python3 -B agent-collaboration-protocol/check_copies.py`. Finally run `git diff --cached --check`.
