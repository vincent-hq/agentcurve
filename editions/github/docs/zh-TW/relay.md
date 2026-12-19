# 分輪接力（進階）

分輪模式由你啟動每一棒，在 tasks/ 逐輪保存需求、成果與驗收，適合想逐檔比較每輪修改的人。平常交辦請用[快速開始](quick-start.md)的委託模式。以下先用一次性的示範目錄試一次。示範中的 planner 與 writer 是這一輪的角色名稱，不是名冊代號。用預設名冊時可由 dots 擔任 planner、muse 擔任 writer。

準備兩個能讀寫同一個本機資料夾的 AI 對話。可用同一工具的兩個全新對話。先關掉自動提交和同步。只用虛構資料，無須安裝套件或設定金鑰。

在 GitHub 版根目錄（含 AGENTS.md 和 scripts 的資料夾）開啟終端機，執行以下指令。每次測試會取得一個新目錄。兩個對話都在 GitHub 版根目錄啟動，使用同一個印出的相對路徑替換下文的「本輪路徑」。

```sh
mkdir -p .trial
round=$(mktemp -d .trial/workshop-XXXXXX) && cp examples/first-relay/brief.md "$round/" && echo "$round"
```

也可以手動把 examples/first-relay 複製到 .trial 下的新資料夾。若工具看不到隱藏資料夾，直接指定完整檔案路徑。

## 1. 給第一棒

> 你是 planner。讀 AGENTS.md 與「本輪路徑」中的 brief.md，完成第一棒。只新增該目錄的 01-plan.md。完成後只告訴我檔案位置。

## 2. 另開對話，給第二棒

> 你是 writer。讀 AGENTS.md 與「本輪路徑」中的 brief.md，依規則執行第二棒。請自行從該目錄取得交接資料，只新增 02-invite.md。缺件就停下告訴我。

不要把第一棒答案貼給第二棒。若只有一位能讀檔，手動提供 brief.md 與第一棒原文，自己存回第二棒結果，記為手動接力。

## 3. 你來驗收

比對兩個檔案。第二棒有沿用第一棒臨時取的示範標題嗎？三段是否共 30 分鐘、含 5 分鐘問答？邀請是否在 150 字內、免寫程式、日期和網址仍待定？在本輪建立 review.md 寫下決定與理由。驗收不會寄出邀請。

可以反過來先叫第二棒，確認它會停下等資料。重複叫第一棒，確認它不覆寫舊成果。要改需求就建立新目錄，將 brief.md 改為 R2 並加入回饋，保留上一輪。

正式使用時，在名冊為各成員的 can_write 加上 `tasks/*/r*/檔名`，例如 `tasks/*/r*/01-plan.md`，再依 [templates/brief.md](../../templates/brief.md) 建立 tasks/短名/r1/brief.md，用[啟動指令](../../prompts/zh-TW/run.md)逐棒執行。成功後可試 [軟體開發案例](../../examples/vibe-coder/brief.md)。本機示範只驗證檔案交接，跨裝置同步另見[工作流程](workflows.md)。
