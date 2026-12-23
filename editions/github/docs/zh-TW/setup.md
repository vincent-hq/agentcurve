# 建立私人團隊

把 `editions/github` 的內容複製到全新的私人儲存庫，確認遠端與 **Private** 標籤。驗證完成前只用虛構資料。將以下指令交給可信任的助手：

> 請閱讀 AGENTS.md 和 SETUP.md，一次只問一個問題，確認我的第一個任務、工具、語言、時區與限制。先提出角色分工和預計變更的檔案，等我確認再編輯。不要索取憑證、提交或推送。

繁體中文工作請將 `language` 設為 `zh-TW`，`sync` 先維持 `local`。確認 `config/owner.json`、`USER.md`、`pm/priorities.md` 與 `agents/roster.json` 的建議變更。每位成員使用唯一的小寫 ID 與專屬輸出路徑，只保留一位總管，並依實際工具能力設定 `duty`、`pickup`、`can_read` 與 `can_write`；只能讀取的成員設為 `observer`，詳見[權限](permissions.md)。執行 `python3 -B scripts/check.py` 確認無誤。只有選用[分輪接力](relay.md)時，才從範本建立 `tasks/workshop/r1/brief.md` 並先審閱，再[啟動第一棒](../../prompts/zh-TW/run.md)。

若要向任何已連線成員交辦，將[委託與交接](requests.md)中的設定訊息貼到各對話，先用手動巡檢跑一次虛構委託。不要建立排程、啟用 Actions 或變更遠端設定。
