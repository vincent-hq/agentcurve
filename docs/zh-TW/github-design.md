# GitHub 版與 Agent 協作協議設計草案

目標是讓使用者在慣用對話裡交辦一次，由總管分工、成員自行讀取上游成果、總管回報。Drive 用試算表，GitHub 用私人儲存庫。Agent 協作協議描述交接結果，各版自行處理儲存、喚醒和權限。此文件是設計，實作進度以各版說明和測試為準。

## 第一次使用

1. 將 GitHub 版獨立複製到新的私人儲存庫。指定一位總管和至少一位成員。每位成員有穩定代號，可使用不同平台或同一平台的不同對話。權限與代號綁定。企劃、撰稿、審稿等角色可在每次指派時選填。
2. 各對話貼一次設定，確認工作區、分支、成員代號、讀寫能力與喚醒方式。先用虛構工作驗證。連接器只有搜尋能力時，清楚回報需要手動轉交。預設不自動同步。
3. 對總管說「請小林排一場三十分鐘的工作坊，再請小文照議程寫邀請，最後請小林核對時間。只給我草稿」。三步共用一筆委託。總管先保存原文和限制，再派工。每次接手只讀授權範圍內的本次資料，完成後寫回成果，使用者不用搬運內容、編輯 JSON 或操作 Git。
4. 單獨傳送「AC 開工」或英文版「AC Check in」只巡檢一次。既有對話照常進行。原有分輪驗收、角色卡、決策紀錄、優先順序及知識庫保留為進階選項。

## Agent 協作協議（Agent Collaboration Protocol）

在根目錄 agent-collaboration-protocol/ 定義語意、欄位對照及兩版共用的機器可讀測試案例。以 Drive 現行行為為相容基準。版號、工具選擇、平台排程與資料位置由各版自行管理。未來新增儲存方式時，也要通過同一批案例。Obsidian 只列為未來可能。

| 概念 | 必要內容 | Drive | GitHub 建議 |
| --- | --- | --- | --- |
| 成員 | 穩定 ID、平台、總管或承辦、接單方式 | Team | 沿用 agents/roster.json，避免兩份名冊 |
| 委託 | 唯一 ID、原始需求、來源與版本、限制、模式、完整有序工作清單 | Requests | requests/委託ID.json，總管一次建立完整計畫 |
| 工作 | 工作 ID、委託 ID、序號、成員 ID、任務、選填角色 | Jobs | 計畫內的 jobs 陣列，每筆有獨立 ID |
| 交付 | 回覆 ID、成果或連結、依據、未決項或受阻原因 | Jobs 回覆欄 | outputs/成員ID/工作ID.json，由承辦者新增 |
| 收件 | 委託回覆 ID、彙整報告、結案狀態 | Requests 回報欄 | reports/委託ID.json，由總管新增 |

- 一份委託可有任意正數步驟，同一人可多次參與。只有完整且有效的 Sent 計畫才可接單。缺件、代號重複、未登記成員、回覆錯配或越權時停止並指出原因。
- Sequence 只開放第一個尚未完成的步驟，其餘 Waiting。Parallel 讓彼此獨立的步驟同時 Ready。承辦者提交 Submitted 且欄位齊全才算 Returned。Blocked 阻斷順序後續，平行則等待其他工作結束。總管回報後成為 Done 或 Stopped。
- 由計畫和交付推導進度，避免多人改寫同一份狀態。交付與結案前重讀最新版，比對身分、工作 ID、順序與既有檔案。重複喚醒不重做，遇衝突停止，不覆寫。改稿另開委託並引用舊編號。保留人工驗收。
- GitHub 提供可離線驗證的派工、查詢待辦、交付、受阻與收件操作，以及只靠檔案交接的說明。工具用明確工作區，不依賴 monorepo 父目錄。舊名冊和 tasks/ 歷史需有相容路徑，不默默提升權限。

## GitHub 專屬管理

- 成員保留 can_write，增加 can_read。預設拒絕未授權路徑。承辦者只讀獲派的需求和必要前序成果，只能新增自己的指定交付。總管只讀寫被授權的計畫與彙整。名冊、設定、腳本、規則、工作流程與本人驗收由本人管理。提供唯讀成員示例。拒絕路徑逃逸、符號連結繞過、冒用其他成員輸出及重複交付。
- 以受信任的既有名冊檢查變更，不能用同一筆變更新增的權限批准自己。工具內的讀寫限制只約束經工具進行的操作。命令列代號、檔名和提交前綴都無法驗明身分。共用憑證的成員在 GitHub 看來是同一身分。
- GitHub 的儲存庫權限決定可見範圍。需要真正隔離讀取時，分開私人儲存庫及憑證，只交換核准過的內容。可選用獨立 GitHub App 身分、受保護分支、必要檢查和 CODEOWNERS 審查來控管合併。檔案路徑篩選只控制工作流程何時觸發。

## 喚醒方式

每位成員獨立選擇手動、平台原生巡檢，或選配的 GitHub Actions 整合。喚醒只提醒執行者檢查待辦，不能授予權限或跳過接單規則。Actions 可以因 push、排程或手動觸發而執行支援的工具，例如 Claude Code。無法保證喚醒使用者原有的聊天視窗。列明認證、用量與費用。未設定時手動模式仍可完成流程。

範本不啟用任何工作流程。只提供不生效的整合說明與事件範例，避免公開留言派工、重複觸發與未受信任內容取得密鑰。獨立執行環境須綁定受信任身分、限定分支、採最小權限並重新檢查待辦。不得自行開啟自動化或變更遠端設定。

## 驗收條件

- 兩版以相同案例驗證五步順序、重複成員、平行部分受阻、錯誤回覆、提早交付、重複巡檢及結案。保留既有 Drive 公式和測試。
- GitHub 版另驗證唯讀、未授權讀取、跨人寫入、路徑逃逸、自行擴權、舊名冊相容與兩個平行交付互不覆寫。以獨立複製的資料夾完成一次虛構端到端流程。
- 兩種語言的首頁、快速開始、設定指令、安全說明與範例一致。明確區分已實測、選配和未支援的功能。

## 官方參考

[GitHub Actions 事件](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows) · [Claude Code GitHub Actions](https://code.claude.com/docs/en/github-actions) · [儲存庫角色](https://docs.github.com/en/organizations/managing-user-access-to-your-organizations-repositories/managing-repository-roles/repository-roles-for-an-organization) · [CODEOWNERS](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-code-owners)
