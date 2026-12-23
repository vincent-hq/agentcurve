# AgentCurve for GitHub

[English](README.md) · **繁體中文**

**交代一次，讓你已經訂閱的 AI 分工、接力，再把成果交回來。**

工作紀錄存在你自己的私人 GitHub 儲存庫。每位 AI 從同一份委託接手，讀取上一棒的成果，Git 留下每次交接的歷史。不用自架伺服器，範本本身不需要 API 金鑰。

## 1. 建立私人儲存庫

把本資料夾的內容（含 .gitignore）複製到一個全新的私人儲存庫，確認 GitHub 顯示 Private。預設團隊是總管 Duet 和兩位承辦者 Dots、Muse。

## 2. 連接你的 Agent

讓各個 AI 能讀寫同一個私人儲存庫，再把[設定訊息](prompts/zh-TW/setup.md)中對應的一段貼到它的固定對話。可以是不同平台，也可以是同一平台的不同對話。

## 3. 開始交辦

> Duet，請 Dots 替週五午休共讀會取一個新的活動名稱，並設計一頁活動網站的文案，再請 Muse 審查內容並逐字沿用 Dots 取的名稱，最後整理給我。日期和報名連結先待定，只給草稿，不要發布。

依序對 Dots、Muse 說「AC 開工」，最後對 Duet 說「AC 開工」收件。就這樣。完整的第一次試用見[快速開始](docs/zh-TW/quick-start.md)。

不一定要透過總管。在 Dots 的對話直接交辦，Dots 就會開單、分派步驟、收件，並在同一個對話回報。總管是預設窗口，只在開單者已離線或你要求時代為收件。

## 進度在哪裡看

問你交辦的那一位就好。也可以打開儲存庫：requests/ 是委託，outputs/ 是各成員的交付，reports/ 是結案回報。狀態與 Drive 版相同，例如 Ready、Waiting、Returned、Blocked、Done。

## 目前支援到哪裡

| | 內容 |
| --- | --- |
| 已離線實測 | 派工、巡檢、交付、受阻與結案，讀寫授權，拒絕路徑逃逸與符號連結，不覆寫，以受信任名冊檢查變更，舊名冊相容，在獨立副本跑完一次流程。[Agent 協作協議案例](protocol/cases.json)在 Drive 版也通過。 |
| 選配，未實測 | 平台原生排程、GitHub 連接器、[GitHub Actions 範例](docs/zh-TW/wake.md)。 |
| 不支援 | 喚醒既有的聊天視窗、驗明實際執行者、在同一個儲存庫內隔離讀取。這些請用 [GitHub 權限](docs/zh-TW/permissions.md)處理。 |

## 進階

- [委託與交接](docs/zh-TW/requests.md)：加入成員、代為收件、角色、指令與沒有工具時的作法
- [權限](docs/zh-TW/permissions.md)：工具能限制什麼、GitHub 才能限制什麼
- [喚醒方式](docs/zh-TW/wake.md)：手動、平台排程、選配的 Actions
- [分輪接力](docs/zh-TW/relay.md)：由你逐棒啟動，逐輪驗收與比較
- [設定助手](SETUP.md)、[個人偏好](USER.md)、[本週目標](pm/priorities.md)、[團隊組合](templates/teams/README.md)、[決策紀錄](decisions/README.md)、[回饋](knowledge/feedback.md)
- [同步與驗收](docs/zh-TW/workflows.md)、[架構](docs/zh-TW/architecture.md)

## 檢查與安全

AI 執行工作時會用 Python 3.9 以上執行 `scripts/ac.py`。維護者可執行 `python3 -B scripts/check.py` 檢查名冊、委託與文件連結，`python3 -B -m unittest discover tests` 執行測試。名冊的讀寫授權只約束經由工具進行的操作，無法取代 GitHub 帳號的實際權限，也無法驗明身分。請只邀請能看見整份工作區的可信任成員，並參閱[安全說明](SECURITY.zh-TW.md)。

採用 [MIT 授權](LICENSE)，由作者獨立維護。歡迎透過 Issues 回報問題、建議與案例，目前不接受外部 PR。詳見[參與方式](CONTRIBUTING.zh-TW.md)。
