# 委託與交接

在慣用的對話交辦一次。總管排好步驟，每位承辦者只讀自己的工作和需要的上游成果，最後由總管彙整回報。狀態規則與 Drive 版相同，並用同一批[共用案例](../../protocol/cases.json)檢查。

## 第一次使用

1. 將本資料夾單獨複製到全新的私人儲存庫。[名冊](../../agents/roster.json)保留一位總管和至少一位承辦者。每位成員有固定代號，可以是不同平台，也可以是同一平台的不同對話。企劃、撰稿等角色可選填在成員或每次指派上。
2. 由本人把每位成員的 `pickup` 設為 `Manual` 或 `Scheduled`。沒有接單方式的成員無法接單。名冊先提交，再讓成員依賴它。
3. 各對話貼一次設定，換掉方括號內容。先用虛構工作測試。若工具只能搜尋檔案，它會回報，改由你手動轉交。

> 你是 [lead]，這個團隊的總管。固定使用此對話。工作區是 [路徑，或私人儲存庫與分支]。現在先讀 AGENTS.md 和 docs/zh-TW/requests.md，確認 agents/roster.json 裡你的代號、讀寫權限與接單方式，回報你能否讀寫工作區、能否執行 python3。我交辦時，先保留我的原文和限制，再用 scripts/ac.py dispatch 一次建立完整計畫。我單獨傳送「AC 開工」時巡檢一次，收件、回報並在此回覆。不要自行建立排程、啟用 Actions 或在工作區外行動。

> 你是 [writer]，只接自己的工作。固定使用此對話。工作區是 [路徑，或私人儲存庫與分支]。現在先讀 AGENTS.md 和 docs/zh-TW/requests.md，確認 agents/roster.json 裡你的代號、讀寫權限與接單方式，回報你能否讀寫工作區、能否執行 python3。我單獨傳送「AC 開工」時巡檢一次，用自己的工具完成第一個 Ready 的工作並交付。不要自行建立排程或在工作區外行動。

4. 接著對總管說，例如「請 planner 排一場三十分鐘的工作坊，再請 writer 照議程寫邀請，最後請 planner 核對時間。只給我草稿」。三步共用一筆委託。你不用在對話之間搬內容、編輯 JSON 或操作 Git。

## 指令

在工作區根目錄執行。必須指定 `--workspace`，工具不依賴上層資料夾。`--as` 是呼叫者自稱的代號，無法證明身分。

| 誰 | 指令 | 用途 |
| --- | --- | --- |
| 任何成員 | `python3 -B scripts/ac.py --workspace . checkin --as 代號` | AC 開工：唯讀巡檢一次。承辦者看到第一個 Ready 的工作，總管看到待收件的委託。 |
| 總管 | `dispatch --as lead --plan plan.json` | 一次寫入完整委託，格式見[計畫範例](../../examples/team/plan.json)。簡單的委託可用 `--request`、`--source`、`--constraints`、`--mode` 和多個 `--job 代號 任務`。改稿加 `--revises R001`。 |
| 承辦者 | `read --as 代號 --job R001-2` | 顯示原始需求、自己的任務，Sequence 時另含前面步驟的交付。不顯示其他內容。 |
| 承辦者 | `deliver --as 代號 --job R001-2 --output 成果 --rationale 依據 --open-questions 未決事項` | 新增一次交付。長篇成果用 `--output-file`。沒有內容就寫 None。 |
| 承辦者 | `block --as 代號 --job R001-2 --reason 原因` | 記錄無法完成的原因。 |
| 總管 | `collect --as lead --request R001`，再 `report --as lead --request R001 --summary 報告` | 讀取所有交付，再以 Done 或 Stopped 結案。 |
| 任何成員 | `status --as 代號` | 查看自己有權看的進度。 |
| 提交前 | `verify-change --as 代號 --base origin/main` | 以受信任基準上的名冊檢查這次變更。 |

每次寫入前都會重讀最新狀態，檔案已存在就拒絕，寫完再讀回確認。重複巡檢不寫入任何資料。遇到衝突就停止。執行 `python3 -B scripts/check.py` 可檢查名冊和所有委託。

## 沒有工具時

能讀寫檔案但無法執行 Python 的 AI，照同樣規則手動建立檔案。總管新增 `requests/R001.json`，填 `id`、`created_by`、`original_request`、`source`、`constraints`、`mode`、`job_count`、`jobs`（每筆含 `id`、`agent`、`assignment`，`role` 選填），最後才把 `dispatch` 設為 `Sent`。承辦者新增 `outputs/自己的代號/工作編號.json`，填 `reply_id`、`agent`、`status`（`Submitted` 或 `Blocked`）、`output`、`rationale`、`open_questions`。總管新增 `reports/R001.json`，填 `reply_id` 和 `report`。不得修改既有檔案。之後請能執行檢查的成員確認結果。

## 同步

在同一個資料夾工作時不需額外步驟。跨裝置或使用連接器時，每位成員巡檢前執行 `git pull --ff-only`，完成後只加入自己新增的檔案，執行 `verify-change`，以 `[代號]` 開頭提交，再推送到已確認的私人遠端。遇到衝突就停下，禁止強制推送。詳見[工作流程](workflows.md)、[權限](permissions.md)和[喚醒方式](wake.md)。

原有 tasks/ 分輪接力、角色卡、決策紀錄、優先順序與知識庫保留為進階選項。
