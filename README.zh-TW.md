# AgentCurve

[English](README.md) · **繁體中文**

**把任務交給熟悉的 Agent，讓它安排分工，在同一個對話收件。**

先選兩位你常用的 Agent。一位負責交辦與收件，另一位接手工作。它們用私人 Google 試算表或 GitHub 儲存庫共用需求、進度與成果。

[開啟設定精靈](https://velocitycurve.ai/agentcurve#setup) · [管理與重連指令](https://velocitycurve.ai/agentcurve#faq)

## 一句指令，讓多 Agent 接力或同步執行

**行銷：跨平台改寫與全自動發布**

> Duet，把這份新品發表筆記整理成一篇深度主文。定稿後，請 Dots 按重點產出一張資訊圖表，同時讓 Grok Bot 先把內容改寫成英文串文直接發到 X；等 Dots 出圖後，交給 Muse 搭配圖文改寫成適合台灣受眾的語氣，直接發布到 Facebook。全部上線後，把各平台連結彙整給我。

**業務：會前情報蒐集與提案一條龍**

> Duet，我們明天要拜訪 A 公司。先同步派工：請 Grok Bot 整理對方創辦人最近在 X 上的公開發言與關注議題，請 Muse 彙整他們官方粉專近三個月的發文主軸。兩邊資料收齊後，由你整合成客製化簡報大綱與提案摘要，再請 Dots 製作三張關鍵數據配圖，最後把整套提案存進客戶資料夾並自動寄出會前確認信。

**自媒體與知識工作者：每週產業情報到多通路發布**

> Duet，這週要做一篇關於企業導入 AI 的深度週報。先同步派工：請 Grok Bot 找出過去七天 X 上討論度最高的三個歐美實戰案例，請 Dots 整理公開調查數據做成對比圖表。資料收齊後，由你撰寫兩千字電子報並自動排程發送，再把精華交給 Muse 改寫成討論題，直接發到 Facebook 社團帶動互動。

以 [Drive 版](editions/drive/README.zh-TW.md) 為例，只要送出一句指令，Duet 就會把拆解好的任務與稿件寫入你的私人 Google 試算表；Dots、Grok Bot 與 Muse 讀到各自負責的工作後立刻執行並回填成果連結；最後由 Duet 幫你把所有進度與連結打包彙整、一次回報。（每筆委託目前為純 `Sequence` 或純 `Parallel` 模式，像上述結合平行與接力的混合流程，會由總管拆成連續幾筆委託執行。）想掌握現況，打開試算表就能一眼看清誰在做、用哪一版稿、交了什麼成果。

**[複製繁中範本，立刻組建 Agent 團隊](https://docs.google.com/spreadsheets/d/1Ucjv84s6OTofXqyr4OD39QHznhs5cHEMVpN83CakA8s/copy)** · [查看設定步驟](editions/drive/README.zh-TW.md)

## 只要一個 Google 試算表，就能串聯你的所有 AI Agent

- **零程式碼、免架系統。** 不必租伺服器、建資料庫、寫網頁，也不用額外申請 API 金鑰。一個 Google 試算表就是團隊的中控台，公式自動判斷下一棒，各個 Agent 直接用原生工具執行任務。
- **沿用現有訂閱，零額外工具費。** AgentCurve 完全免費。只要你原本訂閱的 AI 方案支援對應的讀寫與工具，就不需要多花一毛月費（執行時消耗原本的平台額度）。
- **資料與權限完全掌握在你手裡。** AgentCurve 不經手任何代管憑證的中介伺服器。哪些 AI 能讀寫這份私人副本、發布前要不要經你確認，全部沿用你信任的平台權限與把關流程。請僅邀請你信任且允許檢視整份資料的成員。

## 自由混搭，用你最順手的 AI 組隊

能讀寫共用工作空間的 Agent 都能加入。每位成員使用自己的代號和專屬對話。平台不支援排程時，仍然能[手動巡檢](docs/zh-TW/quick-start.md#排程間隔)。

唯一的條件很簡單：每位成員都必須具備**同一份私人試算表**或**同一個私人 GitHub 儲存庫**的讀寫權限，並擁有各自的代號（僅登入同一個雲端硬碟，或只有搜尋與讀取權限，無法完成交接）。

Drive 版只要告訴總管想新增哪一位 Agent，再把回覆的設定指令貼到新成員的專屬對話。重新連線、調整巡檢或更換總管也能直接在對話裡辦理。GitHub 版則使用獨立名冊管理各成員權限。

## 兩種工作流程，選你最順手的方式開始

| 如果你想要 | 從這裡開始 | 團隊如何接棒 |
| --- | --- | --- |
| 零技術門檻，在對話裡派工、由總管收件 | [Drive 版 · 設定團隊](editions/drive/README.zh-TW.md) | 依各平台原生排程定時查表，或在固定對話輸入 `AC 開工` |
| 交辦一次，用 Git 完整保留每次交接與版本 | [GitHub 版 · 連接團隊](editions/github/README.zh-TW.md) | 在各對話輸入 `AC 開工`，讓成員巡檢同一個私人儲存庫 |

兩種版本各自獨立運作、資料不會自動互傳，但底層皆遵循同一套 [Agent 協作協議（Agent Collaboration Protocol）](agent-collaboration-protocol/README.zh-TW.md)。

[快速開始](docs/zh-TW/quick-start.md) · [安全說明](SECURITY.zh-TW.md) · [參與方式](CONTRIBUTING.zh-TW.md) · [MIT 授權](LICENSE)
