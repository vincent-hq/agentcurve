# 先試一次接力

兩版都能在對話裡交辦。想用私人試算表選 Drive 版，想在私人 GitHub 儲存庫保留每次交接選 GitHub 版。

## Drive 版

1. [建立繁中範本副本](https://docs.google.com/spreadsheets/d/1Ucjv84s6OTofXqyr4OD39QHznhs5cHEMVpN83CakA8s/copy)，確認副本為私人，將副本網址貼入 Home 的 B3。需要詳細步驟時，請看 [Drive 版指南](../../editions/drive/README.zh-TW.md)。
2. 把 B6 的整格文字給 Dots，B5 給 Duet。第一次都附上「不要排程」。確認 Team 的兩列都回報 Manual。
3. 把[共讀邀請](../../prompts/zh-TW/run.md)交給 Duet。依序對 Dots、Duet 說「AC 開工」。核對活動名稱是否從第一棒傳到最後兩行公告。

## GitHub 版

1. 把 editions/github 的內容複製到全新的私人儲存庫，確認顯示 Private。
2. 讓 Duet、Dots、Muse 三個對話都能讀寫這個儲存庫，各貼一次[設定訊息](../../editions/github/prompts/zh-TW/setup.md)。
3. 把 [GitHub 版的交辦範例](../../prompts/zh-TW/run.md)交給 Duet，依序對 Dots、Muse、Duet 說「AC 開工」。核對 Muse 是否沿用 Dots 取的活動名稱。詳見 [GitHub 版快速開始](../../editions/github/docs/zh-TW/quick-start.md)。

## 平台能力

接上新平台前，先用虛構副本逐項測讀取、新增、回讀、他人可見、排程與外部觸發，填進自己的表格。狀態分三種：已實測寫明日期與證據，使用者回報註明來源，其他一律是未驗證。

| 平台與方案 | 日期 | 讀取 | 新增 | 回讀 | 他人可見 | 排程 | 外部觸發 | 狀態與證據 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 本機資料夾與 Python（GitHub 版工具） | 2026-12-19 | 可 | 可 | 可 | 同一資料夾 | 無 | 無 | 已實測（離線），editions/github/tests |
| LibreOffice 重算（Drive 版公式） | 2026-12-19 | 可 | 可 | 可 | 不適用 | 無 | 無 | 已實測（離線），editions/drive/tools/check_mvp.py |
| Codex 的 Google 試算表連接器（方案未記錄） | 2026-12-19 | 可 | 可 | 可 | 未驗證 | 未驗證 | 未驗證 | 原生副本實測，補件、排序和刪列 |
| Claude Duet（方案未記錄） | 2026-12-19 | 可 | 可 | 未單獨驗證 | 對方可見 | 未驗證 | 未驗證 | 使用者手動測試，已核對中英文試算表的派工與結案紀錄 |
| ChatGPT Dots（方案未記錄） | 2026-12-19 | 可 | 可 | 未單獨驗證 | 對方可見 | 未驗證 | 未驗證 | 使用者手動測試，已核對中英文試算表的接單與交付紀錄 |
| Muse（方案未記錄） | 未記錄 | 未驗證 | 未驗證 | 未驗證 | 未驗證 | 未驗證 | 未驗證 | 待測 |
| Grok Bot（方案未記錄） | 未記錄 | 未驗證 | 未驗證 | 未驗證 | 未驗證 | 未驗證 | 未驗證 | 待測 |

依結果分工：能派工也能收件的平台當總管，能讀寫並手動交付的平台當專才，只有合適通知整合的平台可以只負責通知（見 [GitHub 版通知](../../editions/github/docs/zh-TW/requests.md#通知)）。提醒人與真正啟動 Agent 要分開驗收。Drive 版目前沒有通知工具，請維持手動說「AC 開工」。

接著看[如何驗收與改稿](tutorial.md)。
