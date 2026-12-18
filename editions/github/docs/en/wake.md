# Wake-up options

Each member chooses how it is reminded to check. A wake-up only prompts a check. It never grants access or skips the pickup rules. Manual mode always completes the flow.

| Option | How | Status |
| --- | --- | --- |
| Manual | Send “AC Check in” by itself in the member's chat. | Works everywhere. Set pickup to `Manual`. |
| Native schedule | Ask the platform's own scheduled task to send the same check-in. | Depends on each platform and plan. Not tested by this project. Set pickup to `Scheduled` only after it works. |
| GitHub Actions | A workflow runs a supported tool, such as Claude Code, in a separate runner on push, schedule or manual trigger. | Optional and untested. Not enabled by the template. |

An Actions run cannot wake your existing chat window. It is a separate session that reads the repository, checks the inbox and commits its own delivery. It needs its own credential and uses that provider's quota, and GitHub Actions minutes may be billed. Review [events that trigger workflows](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows) and [Claude Code GitHub Actions](https://code.claude.com/docs/en/github-actions) first.

## Inactive Actions example

The template ships no workflow. If you add one, keep it on your private repository, bound to a trusted identity and branch, with minimal permissions, and have it check the inbox again before acting. Do not trigger on issue or pull request comments: that would let public text dispatch work and expose secrets to untrusted content.

```yaml
# Example only. Save as .github/workflows/agentcurve-writer.yml in YOUR private copy
# after reviewing it. Not tested by AgentCurve.
name: agentcurve-writer
on:
  workflow_dispatch:
  schedule:
    - cron: "17 * * * *"
permissions:
  contents: write
concurrency:
  group: agentcurve-writer
  cancel-in-progress: false
jobs:
  check-in:
    if: github.ref == 'refs/heads/main'
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - name: Look for a Ready job
        id: inbox
        run: |
          python3 -B scripts/ac.py --workspace . --trusted-ref HEAD checkin --as writer | tee inbox.txt
          grep -q '^Ready:' inbox.txt && echo "ready=true" >> "$GITHUB_OUTPUT" || true
      - name: Do the job
        if: steps.inbox.outputs.ready == 'true'
        uses: anthropics/claude-code-action@v1
        with:
          anthropic_api_key: ${{ secrets.ANTHROPIC_API_KEY }}
          prompt: >-
            You are writer. Follow AGENTS.md and docs/en/requests.md. Send yourself
            "AC Check in": run checkin, read and deliver your first Ready job only.
            Run verify-change against HEAD, commit with the [writer] prefix and push.
            Never edit other files.
```
