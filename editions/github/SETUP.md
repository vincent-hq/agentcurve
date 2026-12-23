# 建立我的 AI 團隊

先看[快速開始](docs/zh-TW/quick-start.md)。正式使用前，將 editions/github 的內容（含 .gitignore）複製到全新的私人儲存庫根目錄。

將以下指令交給能讀寫私人副本的 AI。

> 請閱讀 AGENTS.md 和 SETUP.md，依下方流程協助我設定。一次只問一個問題，先提出分工與預計變更的檔案，等我確認再寫入。不要提交、推送或索取密鑰。

## 設定助手的流程

1. 請本人確認目前開的是私人副本。可用 git remote -v 對照目標，再由本人檢查 GitHub 顯示 Private。網址本身無法證明可見性。若未確認，只能用虛構示範。
2. 依序詢問想完成的第一件工作、可用工具及讀寫能力、偏好的語言與時區、最重要的限制。不要蒐集無關個資。
3. 提議最小團隊。預設一位總管 duet，加上 dots 和 muse 兩位承辦者，也能從[團隊範本](templates/teams/README.md)挑選。每位成員有固定英文小寫 ID，工具可重複，角色選填且可更換。依各成員實際的讀寫能力設定 duty、pickup、can_read 與 can_write，只能讀的成員設為 observer。詳見[權限](docs/zh-TW/permissions.md)。
4. 列出差異。本人確認後才填 config/owner.json、USER.md、pm/priorities.md、agents/roster.json。保留既有內容。預設 sync 為 local，沒有背景服務。欄位只記錄偏好。
5. 本人選用分輪模式時，才依 templates/brief.md 在 tasks/短名/r1/ 建立 brief.md 草稿，讓本人確認。每棒分配不同檔案，名冊 can_write 使用 tasks/*/r*/檔名，只允許指定成果。若有 Python 3.9+，執行 python3 scripts/check.py 檢查結構。
6. 提供每棒可複製的[啟動指令](prompts/zh-TW/run.md)，說明誰先開始、成果在哪驗收。只在本人啟動時執行。回報尚未測試的能力。
7. 使用委託模式時，提供[委託與交接](docs/zh-TW/requests.md)中總管與每位承辦者的設定訊息，並說明任何已連線成員都能接受委託、開單並收件。先用虛構委託試一次，預設手動巡檢。不建立排程、不啟用 Actions、不變更遠端設定。

預設設定適合繁中使用者。文件語言、交付語言和成員使用的平台分開設定。確認需要跨裝置後再依[同步說明](docs/zh-TW/workflows.md)操作。
