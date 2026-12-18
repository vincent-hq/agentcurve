# AgentCurve for Google Drive

[English](README.md) · **繁體中文**

**複製一張 Google 試算表，就能從一個對話分派工作。** 第一次花幾分鐘連接成員，之後在對話裡直接交辦。不用安裝程式、設定 API 金鑰或綁定 Apps Script。

## 1. 複製範本

**[建立繁中範本副本](https://docs.google.com/spreadsheets/d/1Ucjv84s6OTofXqyr4OD39QHznhs5cHEMVpN83CakA8s/copy)** · [預覽範本](https://docs.google.com/spreadsheets/d/1Ucjv84s6OTofXqyr4OD39QHznhs5cHEMVpN83CakA8s/edit?gid=0#gid=0)

登入 Google 帳戶後建立副本。也可以先預覽，再選「檔案 → 建立副本」。確認副本只有你和信任的成員能存取。將**副本的網址**貼到 Home 的黃色儲存格 B3，表格就會產生每位成員的設定文字。

## 2. 只連接你要用的成員

Team 已列好 Claude Duet、ChatGPT Dots、Muse 和 Grok Bot。這次只用 Duet 和 Dots，其他兩位留在名單上即可，無須設定或刪除。

先確認兩個 AI 都能讀寫你的副本。將 Home **B6** 的整格文字貼到 Dots 的固定對話，再將 **B5** 貼到 Duet 的固定對話。第一次建議兩邊都附上「不要排程」，確認 Team 的兩列都顯示 Manual。

## 3. 在 Duet 說出你想要的結果

> Duet，請替週五午休的 20 分鐘線上共讀寫一則邀請，取個活動名。再請 Dots 依照定稿畫一張方形插圖。最後把文案和圖一起給我，先不要發布。

| 誰接手 | 做了什麼 | 在表裡能看到什麼 |
| --- | --- | --- |
| Duet | 寫好文案，交代 Dots 畫圖 | Requests 保留原始需求和定稿，Jobs 多了一筆繪圖工作 |
| Dots | 讀取定稿，用自己的繪圖工具產圖 | Jobs 記下成果連結，工具無法使用時也會留下原因 |
| Duet | 收回成果，整理給你 | Requests 的 Lead report 留下文案和圖片連結或受阻原因 |

手動模式下，等 Duet 派工後對 Dots 說「開工」，畫好後回到 Duet 說「開工」。全程不用轉貼文案。沒有繪圖工具也可以[先試純文字接力](docs/zh-TW/mvp.md)。

如果平台支援原生排程，設定文字預設會請它每 10 分鐘查表一次。請確認實際頻率和額度。若平台無法主動回覆，回到 Duet 說「開工」即可收件。

## 五個分頁怎麼看？

| 分頁 | 用途 |
| --- | --- |
| Home | 第一次連接成員，換副本時更新網址 |
| Team | 確認誰已連線、如何接單、上次做了什麼 |
| Rules | 讓 AI 知道何時接單、寫在哪裡、如何交回成果 |
| Requests | 一列一個委託，查看原始需求、進度和總管回報 |
| Jobs | 一列一棒，查看負責人、任務、成果和待確認事項 |

每份表有 24 筆委託，每筆最多三棒。請保留列序，表滿時另複製空白範本，並先停用原表的排程。所有連接的成員都可能看見整張表。工具授權和發布確認由各平台處理。
