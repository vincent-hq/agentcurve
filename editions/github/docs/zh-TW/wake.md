# 喚醒方式

每位成員各自選擇提醒巡檢的方式。喚醒只負責提醒，不能授予權限，也不能跳過接單規則。只用手動模式也能完成整個流程。

| 方式 | 作法 | 狀態 |
| --- | --- | --- |
| 手動 | 在該成員的對話單獨傳送「AC 開工」 | 各平台皆可。pickup 設為 `Manual` |
| 平台原生排程 | 用平台本身的排程工作送出同樣的巡檢指令 | 依平台與方案而定，本專案未實測。確認可用後才把 pickup 設為 `Scheduled` |
| GitHub Actions | 在 push、排程或手動觸發時，由獨立執行環境執行支援的工具，例如 Claude Code | 選配，未實測，範本不啟用 |

Actions 無法喚醒你原本的聊天視窗。它是另一個工作階段，讀取儲存庫、巡檢待辦，再提交自己的交付。它需要自己的憑證，會使用該服務的額度，GitHub Actions 分鐘數也可能計費。設定前請先看 [觸發工作流程的事件](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows) 和 [Claude Code GitHub Actions](https://code.claude.com/docs/en/github-actions)。

## 不生效的 Actions 範例

範本不含任何工作流程。若要自行加入，請只放在你的私人儲存庫，綁定受信任的身分與分支，採最小權限，執行前重新檢查待辦。不要用 Issue 或 Pull Request 留言觸發，否則公開文字就能派工，未受信任的內容也可能取得密鑰。

```yaml
# 僅為範例。請審閱後再存成你私人副本的 .github/workflows/agentcurve-writer.yml。
# AgentCurve 未實測。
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
            你是 writer。遵守 AGENTS.md 和 docs/zh-TW/requests.md。
            依「AC 開工」執行 checkin，只讀取並交付第一個 Ready 的工作。
            對 HEAD 執行 verify-change，以 [writer] 開頭提交並推送。不得修改其他檔案。
```
