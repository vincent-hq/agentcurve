# 先試一次接力

如果兩個 AI 對話都能存取同一個資料夾，選 GitHub 版即可在本機試用。若想從固定對話查進度，選 Drive 版。以下路徑以 AgentCurve 根目錄為準。

## Drive 版

1. 依[建置說明](../../editions/drive/README.zh-TW.md)產生空白檔，匯入 Google 試算表並確認權限為私人。
2. 把這份試算表的網址貼到 Home 的 B3。把 B6 的整格文字給 Dots，B5 給 Duet。第一次都附上「不要排程」。確認 Team 的兩列都回報 Manual。
3. 把[共讀邀請](../../prompts/zh-TW/run.md)交給 Duet。依序對 Dots、Duet 說「開工」。核對活動名稱是否從第一棒傳到最後兩行公告。

## GitHub 版

1. 在 editions/github 開啟終端機，依[雙人接力](../../editions/github/docs/zh-TW/quick-start.md)建立一次性的示範目錄。
2. 在兩個新對話分別啟動 planner 與 writer。兩者都從 editions/github 讀寫同一輪資料。
3. 比對 01-plan.md 和 02-invite.md。標題應完全相同，邀請保留 30 分鐘總長和 5 分鐘問答，日期與網址仍待定。

接著看[如何驗收與改稿](tutorial.md)。
