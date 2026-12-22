# 權限

AgentCurve 有兩層控管。決定誰能看到什麼時，請分開看待。

## 名冊與工具能限制的範圍

每位成員在[名冊](../../agents/roster.json)有 `can_read` 和 `can_write`。沒有列出的路徑一律拒絕，`*` 不跨資料夾。在權限之上，`scripts/ac.py` 再套用協議規則：

- 承辦者只讀指派給自己的委託，以及 Sequence 需要的前面步驟交付。只能為 Ready 的工作新增一次 `outputs/自己的代號/工作編號.json`。
- 總管只讀寫被授權的計畫、彙整，以及指派給自己的成果（`outputs/總管代號/*.json`），不能寫入他人成果。
- 名冊、設定、腳本、規則、工作流程與驗收由本人管理。`scripts/check.py` 會拒絕這些路徑的授權，也拒絕寫入他人成果、承辦者寫委託或彙整、總管寫舊版 `tasks/` 成果，以及第二位總管。
- 拒絕含 `..` 的路徑、絕對路徑和符號連結。交付與回報都不會被覆寫。
- 名冊或設定有未提交的修改時，工具拒絕執行。`verify-change --base 基準` 用受信任基準上的名冊判斷變更，變更內新增的權限無法批准自己。只有新增指定檔案能通過。除了本人，任何人修改歷史或本人管理的檔案都會被拒絕。
- `observer` 職責只能讀取，見[團隊範例](../../examples/team/roster.json)。

這些限制只約束經由工具進行的操作。為了推導進度，工具會讀取所有委託和交付，再依授權決定給每位成員看哪些內容。命令列代號、檔名和提交前綴都無法證明是誰做的。共用同一組憑證的成員，在 GitHub 看來就是同一個身分。

## GitHub 真正能限制的範圍

儲存庫權限決定每個帳號能看到什麼。有讀取權的人可以看到所有檔案與完整歷史。需要真正隔離讀取時，請分開私人儲存庫及憑證，只交換本人審閱過的內容。

想控管合併，可以選用：

- 讓自動化成員使用獨立的 GitHub App 或機器帳號，不用你的個人權杖，並只授權單一儲存庫。
- 保護主要分支，要求透過 Pull Request 合併，並把 `python3 -B scripts/check.py` 設為必要檢查。
- 加入 CODEOWNERS，指定由你審查 `agents/`、`config/`、`scripts/`、`AGENTS.md` 與 `.github/`。

```text
# .github/CODEOWNERS 範例（範本未內含）
/agents/   @your-account
/config/   @your-account
/scripts/  @your-account
/AGENTS.md @your-account
/.github/  @your-account
```

工作流程的路徑篩選只決定何時觸發，無法限制它能讀寫什麼。範本不會變更上述任何設定，請自行在儲存庫設定中套用。
