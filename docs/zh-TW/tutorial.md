# 從草稿到驗收

完成[首次接力](quick-start.md)後，假設活動時間改了。先在原始委託補上新時間，再請下一棒修改，保留上一版供比對。

## Drive 版

在 Duet 說「請以 R001 為底稿另開新單，把共讀改為週四午休，保留活動名與 20 分鐘，請 Dots 改邀請後回覆我，不要寄出」。請換成自己的委託編號。

在 Requests 找新編號。總管填好 Jobs 才送出 Sent。預設 Sequence 讓後一棒等到前一棒 Returned。只有工作彼此獨立時才指定 Parallel。若其中一棒 Blocked，平行模式會等其他工作回報。總管彙整後狀態變成 Done 或 Stopped。Done 代表已彙整，對外動作仍須核對平台回報。

## GitHub 版

對 Duet 說「請以 R001 為底稿另開新單，把共讀改為週四午休，保留活動名，請 Dots 修改後由 Muse 再審一次，回覆我，不要發布」。Duet 會另開委託並引用 R001，舊委託與成果保持原樣，你可以在 requests/ 和 outputs/ 比較兩版。若兩台裝置看到不同版本，先停止寫入並[核對同步狀態](../../editions/github/docs/zh-TW/workflows.md)。

想逐輪驗收時改用[分輪接力](../../editions/github/docs/zh-TW/relay.md)：由本人把修改理由寫在原輪 review.md，在 tasks/workshop/r2/brief.md 指出上一輪檔名、新時間與不變條件，再逐棒使用[啟動指令](../../editions/github/prompts/zh-TW/run.md)。
