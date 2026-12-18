# 先試一次接力

想在對話裡交辦，選 Drive 版。兩個 AI 都能讀寫同一個資料夾，也可以選 GitHub 版。只有 GitHub 版需要本機檔案。

## Drive 版

1. 打開 [Drive 版](../../editions/drive/README.zh-TW.md)介紹的繁中 Google 試算表範本，選「檔案 → 建立副本」。確認副本為私人，將副本網址貼入 Home 的 B3。
2. 把這份試算表的網址貼到 Home 的 B3。把 B6 的整格文字給 Dots，B5 給 Duet。第一次都附上「不要排程」。確認 Team 的兩列都回報 Manual。
3. 把[共讀邀請](../../prompts/zh-TW/run.md)交給 Duet。依序對 Dots、Duet 說「開工」。核對活動名稱是否從第一棒傳到最後兩行公告。

## GitHub 版

1. 在 editions/github 開啟終端機，依[雙人接力](../../editions/github/docs/zh-TW/quick-start.md)建立一次性的示範目錄。
2. 在兩個新對話分別啟動 planner 與 writer。兩者都從 editions/github 讀寫同一輪資料。
3. 比對 01-plan.md 和 02-invite.md。標題應完全相同，邀請保留 30 分鐘總長和 5 分鐘問答，日期與網址仍待定。

接著看[如何驗收與改稿](tutorial.md)。
