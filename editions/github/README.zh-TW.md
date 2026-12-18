# AgentCurve for GitHub

[English](README.md) · **繁體中文**

[了解架構](docs/zh-TW/architecture.md)

**交代一次，讓不同 AI 接力完成工作。**

第一位 AI 設計工作坊，第二位 AI 直接讀議程、原始需求與未決事項，寫出邀請文。你打開兩份成果就能驗收，換工具也不必重講背景。

AgentCurve 讓你用自己的私人 GitHub Repo 保存團隊記憶。任務與成果是一般檔案，Git 留下修改歷史。無須自架伺服器，範本本身不需要 API 金鑰。

[試一次雙人接力](docs/zh-TW/quick-start.md) · [建立私人團隊](SETUP.md) · [試試 Vibe Coding](examples/vibe-coder/brief.md)

## 交代一次，由總管派工

熟悉接力之後，可以讓總管負責派工。你對總管說出需求，它在 requests/ 寫下一筆完整委託。每位承辦者只讀自己的工作和需要的上游成果，把交付放進 outputs/。總管收齊後在你的對話回報。狀態與欄位和 Drive 版一致，詳見[委託與交接](docs/zh-TW/requests.md)。

| | 內容 |
| --- | --- |
| 已離線實測 | 用 `scripts/ac.py` 派工、巡檢、交付、受阻與結案。讀寫授權、拒絕路徑逃逸與符號連結、不覆寫、以受信任名冊檢查變更、舊名冊相容，以及在獨立副本跑完一次流程。[共用案例](protocol/cases.json)在 Drive 版也通過。 |
| 選配，未實測 | 平台原生排程、GitHub 連接器、[GitHub Actions 範例](docs/zh-TW/wake.md)。 |
| 不支援 | 喚醒既有的聊天視窗、驗明實際執行者、在同一個儲存庫內隔離讀取。這些請用 [GitHub 權限](docs/zh-TW/permissions.md)處理。 |

## 先用虛構資料試一次

準備兩個能讀寫同一個本機資料夾的 AI 對話。同一工具開兩個新對話也可以。

```sh
# 從 AgentCurve 根目錄執行，獨立副本略過下一行
cd editions/github
mkdir -p .trial
mkdir .trial/demo && cp examples/first-relay/brief.md .trial/demo/
```

**第一棒**

> 你是 planner。讀 AGENTS.md 和 .trial/demo/brief.md，完成第一棒，只新增 .trial/demo/01-plan.md。

**另開對話交給第二棒**，不用貼上第一棒的答案。

> 你是 writer。讀 AGENTS.md 和 .trial/demo/brief.md，自行取得交接資料，完成第二棒，只新增 .trial/demo/02-invite.md。缺件就停下回報。

**驗收**時看看第二棒是否沿用第一棒自訂的示範標題，保留 30 分鐘與 5 分鐘問答，並讓日期和網址維持待定。將決定寫入 .trial/demo/review.md。重試請用[全新的目錄](docs/zh-TW/quick-start.md)。

## 把它變成你的工作區

將 editions/github 的內容（含 .gitignore）複製到全新的私人儲存庫根目錄。兩個對話都從該根目錄啟動。

把下面這段話交給能編輯私人副本的 AI。

> 請依 SETUP.md 引導我建立 AI 團隊。一次問一個問題，先了解我想完成的工作和手邊的工具。讓我確認分工再設定，最後給我第一份任務的接力指令。

| 想做的事 | 從這裡開始 |
|---|---|
| 讓 AI 了解你的工作 | [個人偏好](USER.md)、[本週目標](pm/priorities.md) |
| 決定誰負責什麼 | [成員名冊](agents/roster.json)、[五種團隊組合](templates/teams/README.md) |
| 分派工作與交接 | [任務範本](templates/brief.md)、[啟動指令](prompts/zh-TW/run.md) |
| 收下或要求修改 | [本人驗收](templates/review.md)、[新輪次與同步](docs/zh-TW/workflows.md) |
| 累積判斷與經驗 | [決策紀錄](decisions/README.md)、[回饋](knowledge/feedback.md) |

## 哪些 AI 能參加？

先確認工具能否讀寫同一份檔案。可用本機工作區、私人 GitHub 連接器，或由你手動轉交。各品牌的方案與授權不同，目前沒有逐一完成跨平台實測。預設由你在各對話說「AC 開工」或啟動下一棒，範本不會自動喚醒其他 AI。其他選項見[喚醒方式](docs/zh-TW/wake.md)。

和 Google Drive 版共用派工、交接、驗收與回饋的概念。GitHub 版以檔案和 Git 同步，適合想追蹤每次修改的使用者。幕僚長、軍師團和派工者都可自由選用。

## 加入其他 Agent

凡是能讀寫同一個私人儲存庫或同一個工作目錄的 Agent 都能參與。planner 和 writer 是起點。請在 [名冊](agents/roster.json) 的陣列中加入成員，例如下方的審稿員。每位成員使用不同的小寫代號和交付路徑。

```json
{"id":"reviewer","role":"reviewer","platform":"custom","can_write":["tasks/*/r*/03-notes.md"]}
```

在 brief.md 寫明審稿員讀取前兩份成果後交付 03-notes.md。若要撰稿者再修訂，在 writer 的 can_write 加入 `tasks/*/r*/04-revision.md`。執行 `python3 -B scripts/check.py` 檢查名冊。由你啟動各步驟，跨裝置時先同步同一分支。要參與委託模式，成員另需 `duty`、`pickup`、`can_read`，並在 `can_write` 加入 `outputs/代號/*.json`，可參考[團隊範例](examples/team/roster.json)。

## 檢查與安全

有 Python 3.9 以上即可選用 `python3 scripts/check.py` 檢查名冊、任務結構及文件連結。執行 `python3 -m unittest discover tests` 可跑測試。名冊的讀寫授權只約束經由工具進行的操作，無法隔離 GitHub 帳號的實際權限，也無法驗明身分。請只邀請能看見整份工作區的可信任成員，並參閱[權限](docs/zh-TW/permissions.md)與[安全說明](SECURITY.zh-TW.md)。

採用 [MIT 授權](LICENSE)，由作者獨立維護。歡迎透過 Issues 回報問題、建議與案例。目前不接受外部 PR。詳見[參與方式](CONTRIBUTING.zh-TW.md)。
