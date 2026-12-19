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

## 排程間隔

成員只有在巡檢時才會看到新的交接。排程間隔就是每一棒最多要等多久才有人接手，也決定總管多久才拿到最新成果。依序的委託每一棒都要等一次，例如每小時巡檢、四個步驟的委託，從派工到總管回報可能要四到五小時。想加快某一棒，直接對那位成員說「AC 開工」。

AgentCurve 的成員要是能自行排程、讀寫試算表或儲存庫的 Agent。各 Agent 能設定的最短間隔不同，也常更新。下表註明查證日期，實際以你的 Agent 設定畫面為準。

| Agent | 最短間隔 | 查證日期 |
| --- | --- | --- |
| Muse | 10 分鐘 | 2026-12-18 |
| ChatGPT Dots | 30 分鐘 | 2026-12-18 |
| Claude Duet | 1 小時 | 2026-12-18 |
| Grok Bot | 5 分鐘 | 2026-12-19 |
| Claude Code 雲端排程 | 1 小時 | 2026-12-19 |

Agent 更新後請重新核對。間隔越短越即時，但每次巡檢都會消耗額度，Grok 官方也提醒短間隔可能一天用完一週的額度。

ChatGPT、Claude、Gemini、Grok 的一般聊天服務不在表內。它們的排程多半只能定時回覆一則訊息，最短也要每小時或每天一次，能否穩定讀寫試算表尚未驗證，目前不建議當成員。

範本的設定指令會請成員每 10 分鐘巡檢，Agent 不支援時會改用它允許的最短間隔。正式依賴排程前，先用虛構副本確認成員真的會按時巡檢，並在 Team 的 D 欄看到更新。

更即時的通知方式，例如交接完成時直接喚醒下一位成員，列在未來更新項目。

接著看[如何驗收與改稿](tutorial.md)。
