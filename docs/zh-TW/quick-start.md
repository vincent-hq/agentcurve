# 先試一次接力

想在對話裡交辦，選 Drive 版。兩個 AI 都能讀寫同一個資料夾，也可以選 GitHub 版。只有 GitHub 版需要本機檔案。

## Drive 版

1. [建立繁中範本副本](https://docs.google.com/spreadsheets/d/1Ucjv84s6OTofXqyr4OD39QHznhs5cHEMVpN83CakA8s/copy)，確認副本為私人，將副本網址貼入 Home 的 B3。需要詳細步驟時，請看 [Drive 版指南](../../editions/drive/README.zh-TW.md)。
2. 把 B6 的整格文字給 Dots，B5 給 Duet。第一次都附上「不要排程」。確認 Team 的兩列都回報 Manual。
3. 把[共讀邀請](../../prompts/zh-TW/run.md)交給 Duet。依序對 Dots、Duet 說「AC 開工」。核對活動名稱是否從第一棒傳到最後兩行公告。

## GitHub 版

1. 在 editions/github 開啟終端機，依[雙人接力](../../editions/github/docs/zh-TW/quick-start.md)建立一次性的示範目錄。
2. 在兩個新對話分別啟動 planner 與 writer。兩者都從 editions/github 讀寫同一輪資料。
3. 比對 01-plan.md 和 02-invite.md。標題應完全相同，邀請保留 30 分鐘總長和 5 分鐘問答，日期與網址仍待定。
4. 想交代一次就好，依[委託與交接](../../editions/github/docs/zh-TW/requests.md)設定總管與承辦者，再把[總管派工範例](../../editions/github/prompts/zh-TW/run.md)交給總管。

接著看[如何驗收與改稿](tutorial.md)。
