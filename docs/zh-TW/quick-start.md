# 先試一次接力

兩版都能在對話裡交辦。想用私人試算表選 Drive 版，想在私人 GitHub 儲存庫保留每次交接選 GitHub 版。

## Drive 版

[開啟設定精靈](https://velocitycurve.ai/agentcurve#setup)，選擇兩位 Agent。建立私人副本後，把網址貼回精靈，依序連接協作成員和總管。每位 Agent 都為這份副本開一個專屬新對話，避免「AC 開工」接錯工作。日後可從總管對話[管理成員、巡檢與交接](../../editions/drive/docs/zh-TW/mvp.md#對話管理與升級)。也可以直接複製[管理與重連指令](https://velocitycurve.ai/agentcurve#faq)。

### 沒有精靈時的手動步驟

1. [建立繁中範本副本](https://docs.google.com/spreadsheets/d/1Ucjv84s6OTofXqyr4OD39QHznhs5cHEMVpN83CakA8s/copy)，確認副本為私人，將副本網址貼入 Home 的 B3。需要詳細步驟時，請看 [Drive 版指南](../../editions/drive/README.zh-TW.md)。
2. 把 B6 的整格文字給 Dots，B5 給 Duet。第一次都附上「不要排程」。確認 Team 的兩列都回報 Manual。
3. 對 Duet 說：

   > 請 Dots 替「週五午休，線上共讀 20 分鐘」取一個新活動名並寫一句邀請。你收到後沿用名稱，整理成兩行公告回覆我。

   依序對 Dots、Duet 說「AC 開工」。兩行公告用的是 Dots 取的名稱，就成功了。

## GitHub 版

1. 把 editions/github 的內容複製到全新的私人儲存庫，確認顯示 Private。
2. 讓 Duet、Dots、Muse 三個對話都能讀寫這個儲存庫，各貼一次[設定訊息](../../editions/github/prompts/zh-TW/setup.md)。
3. 對 Duet 說：

   > 請 Dots 替週五午休共讀會取名並寫一頁活動網站文案，再請 Muse 審稿並沿用同一個名稱，最後整理給我。日期和報名連結先待定。

   依序對 Dots、Muse、Duet 說「AC 開工」。Muse 審過的文案沿用 Dots 取的名稱，就成功了。詳見 [GitHub 版快速開始](../../editions/github/docs/zh-TW/quick-start.md)。

## 排程間隔

成員只有在巡檢時才會看到新的交接。排程正常運作時，每一棒通常會在下一次巡檢時接手；實際等待時間仍可能受到平台排程、額度與服務狀態影響。依序的委託每一棒都要等一次，例如每小時巡檢、四個步驟的委託，從派工到總管回報可能要四到五小時。想加快某一棒，直接對那位成員說「AC 開工」。

AgentCurve 的成員要是能自行排程、讀寫試算表或儲存庫的 Agent。各 Agent 能設定的最短間隔不同，也常更新。下表註明查證日期，實際以你的 Agent 設定畫面為準。

| Agent | 最短間隔 | 查證日期 |
| --- | --- | --- |
| Muse | 10 分鐘 | 2026-12-18 |
| ChatGPT Dots | 30 分鐘 | 2026-12-18 |
| Claude Duet | 1 小時 | 2026-12-18 |
| Grok Bot | 5 分鐘 | 2026-12-19 |
| Claude Code 雲端排程 | 1 小時 | 2026-12-19 |

Agent 更新後請重新核對。

每次排程觸發都會開一個新對話，重新讀取規則與整份試算表，再跑一次 Agent。即使沒有新工作，也會消耗 token 與方案額度。間隔越短越即時，但花費也越高，Grok 官方也提醒短間隔可能一天用完一週的額度。建議依工作的急迫程度設定間隔，沒有進行中的委託時暫停排程，需要時再對成員說「AC 開工」。

ChatGPT、Claude、Gemini、Grok 的一般聊天服務不在表內。它們的排程多半只能定時回覆一則訊息，最短也要每小時或每天一次，能否穩定讀寫試算表尚未驗證，目前不建議當成員。

新版 Drive 範本依前四個平台設定巡檢間隔，自訂成員預設每 10 分鐘巡檢。無法建立排程時先使用 Manual。正式依賴排程前，先用虛構副本確認成員真的會按時巡檢，並在 Team 的 D 欄看到更新。

更即時的通知方式，例如交接完成時直接喚醒下一位成員，列在未來更新項目。

看到最後一棒的成果和總管的回報，就代表跨 Agent 接力成功，設定完成。
