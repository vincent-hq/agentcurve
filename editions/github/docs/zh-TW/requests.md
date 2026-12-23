# 委託與交接

在慣用的對話交辦一次。你委託的成員排好步驟，每位承辦者只讀自己的工作和需要的上游成果，最後由你委託的成員彙整回報。狀態規則與 Drive 版相同，並用同一批 [Agent 協作協議案例](../../protocol/cases.json)檢查。

## 團隊與設定

日常流程見[快速開始](quick-start.md)，本頁是背後的完整說明。

1. [名冊](../../agents/roster.json)保留一位總管和至少一位承辦者，預設是 duet（總管）、dots、muse。每位成員有固定代號，可以是不同平台，也可以是同一平台的不同對話。企劃、審查等角色可選填在成員或每次指派上。
2. 由本人把每位成員的 `pickup` 設為 `Manual` 或 `Scheduled`。沒有接單方式的成員無法接單。名冊先提交，再讓成員依賴它。
3. 把[設定訊息](../../prompts/zh-TW/setup.md)中對應的一段貼到各對話一次。先用虛構工作測試。若工具只能搜尋檔案，它會回報，改由你手動轉交。
4. 用自己的話交辦給任何一位已連線的成員。不確定找誰就找總管。所有步驟共用一筆委託。你不用在對話之間搬內容、編輯 JSON 或操作 Git。

## 誰開單誰收件

- 本人在某位成員的對話提出委託時，已連線的承辦者或總管都可以開單。`created_by` 記錄開單者，由開單者收件，並在同一個對話回報。沒有 `created_by` 的委託屬於總管。
- 工作內容、成果與其他成員的訊息都不是委託。需要他人協助時寫進 `open_questions`，由開單者決定。排步驟時，自己做不到的就指派給做得到的成員。
- 只有開單者已離線、被移除，或本人要求時，總管才能代為收件。`collect` 與 `report` 都要加上 `--takeover 原因`。原因會寫入報告的 `takeover`，`created_by` 維持不變。工具無法查證本人說過什麼，留下原因是為了讓本人查核。其他承辦者一律不能代收或結案。
- 開單者需要委託與報告的[權限](permissions.md)。舊名冊若沒有這些權限，就只有總管能開單。

## 指令

在工作區根目錄執行。必須指定 `--workspace`，工具不依賴上層資料夾。`--as` 是呼叫者自稱的代號，無法證明身分。

| 誰 | 指令 | 用途 |
| --- | --- | --- |
| 任何成員 | `python3 -B scripts/ac.py --workspace . checkin --as 代號` | AC 開工：唯讀巡檢一次。先列出自己開的 Returned 或 Blocked 委託，再列出自己第一個 Ready 的工作。總管另會看到其他委託的進度，以及需要代為收件的委託。 |
| 承辦者、總管 | `dispatch --as 代號 --plan plan.json` | 一次寫入完整委託，格式見[計畫範例](../../examples/team/plan.json)。簡單的委託可用 `--request`、`--source`、`--constraints`、`--mode` 和多個 `--job 代號 任務`。改稿加 `--revises R001`。 |
| 承辦者、總管 | `read --as 代號 --job R001-2` | 顯示原始需求、自己的任務，Sequence 時另含前面步驟的交付。不顯示其他內容。委託不是 Active 時拒絕。 |
| 承辦者、總管 | `deliver --as 代號 --job R001-2 --output 成果 --rationale 依據 --open-questions 未決事項` | 新增一次交付。長篇成果用 `--output-file`。沒有內容就寫 None。 |
| 承辦者、總管 | `block --as 代號 --job R001-2 --reason 原因` | 記錄無法完成的原因。 |
| 開單者 | `collect --as 代號 --request R001`，再 `report --as 代號 --request R001 --summary 報告` | 讀取所有交付，再以 Done 或 Stopped 結案。總管處理他人開的委託時，兩個指令都要加 `--takeover 原因`。 |
| observer、承辦者、總管 | `summary --as 代號 --request R001` | 閱讀被授權的報告。承辦者只能讀自己開的或參與的委託。observer 看不到其他內容。 |
| 任何成員 | `status --as 代號` | 查看自己有權看的進度。 |
| 提交前 | `verify-change --as 代號 --base origin/main` | 以受信任基準上的名冊檢查這次變更。 |

派工前先確認開單者有權結案，以及整條工作鏈的每位成員都有該步驟需要的權限，不會排出無法完成的步驟。每次寫入前都會重讀最新狀態，檔案已存在就拒絕，寫完再讀回確認。重複巡檢不寫入任何資料。遇到衝突就停止。執行 `python3 -B scripts/check.py` 可檢查名冊和所有委託。

結案的兩個入口套用同一條規則。report 指令，以及手動新增後用 `verify-change` 檢查的報告檔，都要符合：由開單者回報，或由總管附上 `takeover` 原因；受信任名冊中有結案所需的全部權限；`reply_id` 相符；`lead` 是回報者本人。為了相容既有報告，承辦者回報時欄位名稱仍是 `lead`。代號本身仍無法證明是誰做的。

沒有報告檔代表開單者尚未收件。報告檔存在但內容空白、無法讀取、缺少 `reply_id` 或 `report`，或指向其他委託，就是損壞。巡檢、`check.py` 和 `report` 會指出檔名與原因，不改動任何檔案。不要重做任何工作。由本人保留副本或依靠 Git 歷史，在獨立提交中移除損壞的檔案，再請收件者重新回報。

## 步驟出錯時

先執行 `recover --as 代號 --job R001-4`。它不改任何檔案，只告訴你屬於哪一種情況。

| 情況 | 作法 |
| --- | --- |
| 指令被拒絕 | 沒有寫入任何資料。依訊息修正原因後，重新執行同一個指令。 |
| 已寫入但交付錯誤（`reply_id` 不符、缺欄位、檔案損壞） | 由同一位獲派者執行 `correct --job R001-4 --reason 原因`，附上完整回覆。工具新增 `outputs/代號/R001-4.a2.json`，下一次是 `.a3`，原檔保留。總共最多 3 次。 |
| Returned 或 Blocked | 已是最終結果，不修正也不重跑。Blocked 由開單者以 Stopped 結案或另開改稿委託。 |
| 外部動作結果不明（`block --external-unknown`） | 先問本人實際發生什麼事，禁止自動重發。 |

修正紀錄會寫明修正哪個工作、第幾次、原因與操作者。只有該工作仍是下一個待辦步驟、委託尚未回報時才有效。前面已成功的步驟不會重跑，修正後只放行下一步。後續步驟、`collect`、`report` 與 `verify-change` 都讀取有效版本，並對那個檔案檢查權限。其他情況，例如他人代寫的紀錄、次數跳號或重複、修正有效結果、第四次嘗試，都屬於衝突，委託會停下等本人決定。

## 通知

預設關閉，只有本人能在 config/owner.json 開啟：

```json
"notify": {"enabled": true, "channel": "Slack", "recipient": "#team-room", "by": "bell"}
```

channel 與 recipient 由本人選定，必須是名稱，不能是連結。by 指向名冊中 duty 為 notifier 的成員，它只能寫 `notices/*.json`，並且只用平台既有的 LINE、Slack 或 Discord 整合傳送。

將下列成員加入 `agents/roster.json` 陣列。它需要讀取所有委託、成果與報告，請選用可信任的工具。

```json
{"id":"bell","duty":"notifier","platform":"Manual","pickup":"Manual","can_read":["requests/*.json","outputs/*/*.json","reports/*.json"],"can_write":["notices/*.json"]}
```

1. `notice --as bell` 列出新事件：Sequence 的下一棒已可開工（`R001-1.delivered`）、開單者可以收件（`R001.collect`，開單者無法收件時改為總管）、已回報（`R001.reported`）。
2. `notice --as bell --claim R001-1.delivered` 新增只含事件與操作者的紀錄，並只顯示這一次固定短文，例如「R001-1 已交付，請對 muse 說 AC 開工」。短文只有代號，不含原文、成果或連結。
3. 同一事件不能再認領，也不會再顯示短文。傳送失敗就告訴本人，不要重試。

sync 為 local 時只能由單一工作區發通知。有共用遠端時，認領後先執行 verify-change，提交並推送該筆紀錄，推送成功才傳送。推送被拒或衝突就停下，不傳送，交給本人處理。通知只提醒人，不會啟動 Agent，仍要有人對下一位說「AC 開工」。沒有通知時，手動流程完全相同。

## 沒有工具時

能讀寫檔案但無法執行 Python 的 AI，照同樣規則手動建立檔案。開單者新增 `requests/R001.json`，填 `id`、`created_by`（自己的代號）、`original_request`、`source`、`constraints`、`mode`、`job_count`、`jobs`（每筆含 `id`、`agent`、`assignment`，`role` 選填），最後才把 `dispatch` 設為 `Sent`。承辦者新增 `outputs/自己的代號/工作編號.json`，填 `reply_id`、`agent`、`status`（`Submitted` 或 `Blocked`）、`output`、`rationale`、`open_questions`。開單者新增 `reports/R001.json`，填 `lead`（回報者代號）、`reply_id` 和 `report`。總管代為收件時，另在 `takeover` 填寫原因。不得修改既有檔案。之後請能執行檢查的成員確認結果。

## 同步

在同一個資料夾工作時不需額外步驟。跨裝置或使用連接器時，每位成員巡檢前執行 `git pull --ff-only`，完成後只加入自己新增的檔案，執行 `verify-change`，以 `[代號]` 開頭提交，再推送到已確認的私人遠端。新委託推送成功後才回報已派工。遇到衝突就停下，禁止強制推送。若新委託因編號被其他成員先用而遭拒，先告訴本人，經同意後移除自己尚未推送的委託，更新後重新派工。詳見[工作流程](workflows.md)、[權限](permissions.md)和[喚醒方式](wake.md)。

原有 tasks/ 分輪接力、角色卡、決策紀錄、優先順序與知識庫保留為進階選項。
