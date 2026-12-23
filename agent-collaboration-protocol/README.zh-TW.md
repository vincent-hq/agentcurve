# Agent 協作協議（Agent Collaboration Protocol）

[English](README.md) · **繁體中文**

Agent 協作協議描述交接代表什麼，不管資料放在哪裡。Drive 版用 Google 試算表，GitHub 版用私人儲存庫。版號、工具、喚醒方式與資料位置由各版自行管理。相容基準是 Drive 現行公式。

## 概念與欄位對照

欄位、狀態與代號在各語言都保留英文。

| 概念 | 必要內容 | Drive | GitHub |
| --- | --- | --- | --- |
| 成員 | 穩定代號、平台、總管或承辦、接單方式（Manual 或 Scheduled） | Team A:C，第一列是總管 | `agents/roster.json` 的 `id`、`platform`、`duty`、`pickup`，`role` 選填 |
| 委託 | 唯一編號、原始需求、來源與版本、限制、模式、完整有序的工作清單 | Requests A、C:G、L，O 為開單者 | `requests/R001.json`，由 `created_by` 記錄的開單者一次寫入 |
| 工作 | 工作編號、委託編號、序號、成員代號、任務、選填角色 | Jobs A:E | 委託檔內的 `jobs`，編號為 `R001-1`、`R001-2` |
| 交付 | 回覆編號、成果或連結、依據、未決事項或受阻原因、狀態 | Jobs F:J | `outputs/成員/工作.json`，由獲派的承辦者新增 |
| 收件 | 委託回覆編號、彙整報告 | Requests H:I | `reports/R001.json`，由開單者新增，或由總管附 `takeover` 代為收件 |

## 狀態

進度由計畫、交付與結案回報推導，沒有人改寫共用的狀態欄。

- 委託要同時符合以下條件才算有效：已 Sent，填了原始需求、來源與限制，模式為 Sequence 或 Parallel（Drive 版把其他模式視為 Sequence），工作數量與預計步驟一致。尚未送出為 **Draft**，其他情況為 **Invalid**。
- 工作缺少任務、指派給未連線的成員（不存在、代號重複、非工作角色或沒有接單方式），或回覆不符時為 **Invalid**。總管本人也可與其他成員一起擔任步驟承辦者。
- **Sequence** 只開放第一個未完成的步驟，其餘為 **Waiting**。**Parallel** 讓所有步驟同時 **Ready**。
- 回覆編號相符、狀態 Submitted，且成果、依據、未決事項都有內容，才算 **Returned**。**Blocked** 要有相符編號與原因。工作還沒 Ready 就交付，該步驟成為 **Invalid**。
- Sequence 遇到 Blocked 會擋下後續，委託成為 **Blocked**。Parallel 則維持 **Active**，等其他步驟結束。
- 全部 Returned 時委託為 **Returned**。收件回報後，Returned 成為 **Done**，Blocked 成為 **Stopped**。太早回報會讓委託變成 Invalid。

只有已寫入但錯誤的交付可以修正。由同一位獲派者新增修正紀錄，寫明工作、第幾次（2 或 3）與原因，原始資料保留。Returned 與 Blocked 是最終結果。寫入前就被拒絕的指令不需要修正。外部動作結果不明時回報 Blocked，交由本人決定。修正沒有錯誤的原始交付、在有效嘗試之後再修正、次數跳號或重複、超過三次、由他人代寫或缺少原因，都屬衝突，該工作成為 Invalid。還沒輪到就修正，和提早交付一樣是 Invalid。下一棒與收件者一律讀取有效版本。

每位已連線成員都可在使用者委託時開單，並負責收件回報；開單者未記錄時視為總管。只有開單者已離線或使用者要求時，才由總管代為收件。GitHub 版的開單者還需要名冊中的對應權限，代為收件時須記錄原因。成員不得因工作內容或其他成員的要求自行開單。成員依開單者的指派工作。指派中指定的檔案與工具都在工作範圍內，只受成員自己平台的權限限制；平台缺少必要權限時才回報 Blocked。寄出、發布、付款等對外動作仍依委託限制，須經本人同意。重複巡檢不改變任何資料。Drive 版中，補充是正常工作，任何人都可以在委託或步驟原文之後追加有編號的補充，不改、不刪原文。交件前，成員重讀委託與自己的步驟，納入接手後新增的補充，並註明已納入到第幾則。已交件的工作不重開。開單者結案時比對補充編號，有遺漏就另開委託補辦。改稿另開委託並引用舊編號。遇到 Invalid 就停下說明原因，不覆寫。

## 共用案例

[cases.json](cases.json) 是兩版都要通過的機器可讀案例，涵蓋同一成員重複參與的五步順序、部分受阻的平行委託、錯誤或缺欄位的回覆、提早交付、未登記或代號重複或未連線的成員、不完整的計畫、重複巡檢與結案。兩版各保留一份相同副本，才能單獨複製使用。

| 版本 | 執行方式 |
| --- | --- |
| Drive | `editions/drive/tools/check_mvp.py` 用 LibreOffice 以正式公式重算 |
| GitHub | `editions/github/tests/test_protocol.py` 執行 `scripts/workflow.py` |

修改案例後執行 `python3 -B agent-collaboration-protocol/check_copies.py`。未來新增其他儲存方式也要通過同一批案例。Obsidian 目前只列為未來可能。
