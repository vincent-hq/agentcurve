# 維護 Google 試算表範本

一般使用者請[直接複製範本](../../README.zh-TW.md)。重建母版時，請在 editions/drive 目錄用 Node.js 18 以上執行以下指令。

```sh
node tools/sheets_batch.mjs zh-TW > /tmp/agentcurve-zh.json
node tools/sheets_batch.mjs en > /tmp/agentcurve-en.json
```

每份 JSON 對應一次 Google Sheets spreadsheets.batchUpdate。請只套用到**唯一分頁 ID 為 0 的全新空白試算表**，勿套用到工作副本。腳本只產生請求內容，不會連線或變更權限。若換發母版，請先更新release.json 中的公開範本 ID。Home B3 留白，母版只開放檢視。

初始列數用於排版。Team E、Requests A:B、J:K 與 N、Jobs A、C、K、L 與 N、Fixes J:K 的 MAP 公式位於第 2 列，會自動延伸。每個公式欄都有僅警告的保護，本人仍可確認後修改。View 依狀態排序並複製 Job ID、Request ID、Agent ID、Assignment、狀態與 Jobs L，不含任何回覆內容。Settings B11 計算戳記與指紋不符的列數，大於 0 時所有 Ready 步驟暫停放行。列蓋戳記後，指紋只讀取 Requests C:E 與 Jobs E 到戳記記錄的長度，所以接在原文後面的補充仍然相符。成員代號、模式與步驟數須完全一致。暫停期間，已完成的步驟維持原結果。只填輸入欄，勿整列寫入。若空列不足，先在分頁底部加列。在測試副本新增第五位成員與五步驟委託，確認超過原始列數後仍能取得編號與狀態。確認將公開母版網址貼入 B3 時不會產生可用的設定指令。

發布前請在 Google 試算表測試副本確認 View。空表只顯示標題，加入第一筆工作後，第 2 列應顯示完整六欄。再加入不同狀態的工作，確認排序後每筆編號、承辦者與成果來源仍相符。離線版使用不同的排序函式。

## 本機回歸測試

需要 Python 3.9 以上、openpyxl 和 LibreOffice。XLSX 只提供本機測試用的單列公式。發布動態版本請使用上方的原生試算表請求。

```sh
python3 -m venv .venv
. .venv/bin/activate
python3 -m pip install -r requirements.txt
node tools/build_mvp.mjs cases.xlsx zh-TW
python3 tools/check_mvp.py cases.xlsx
```

請用未占用的檔名。測英文時將 zh-TW 換成 en。檢查也會重算 [protocol/cases.json](../../protocol/cases.json) 的 Agent 協作協議案例，GitHub 版必須通過同一批案例。請讓這份副本與 AgentCurve 根目錄的版本保持一致。測試也會用 Fixes 分頁跑完所有補件案例，並為列序重算兩次：先是在 Requests C:E 與 Jobs E 追加補充的原狀，再套用只排序 Requests C:G、整列排序、排序後再排回、刪除委託列、只排序 Jobs D:E、刪除步驟列、改動已蓋戳記的原文，以及在前綴相同的兩個步驟間排序。確認補充仍然有效、被移動或改動的列成為 Invalid、已完成的委託維持原結果、暫停期間沒有任何 Ready，且 Home 出現警告。離線 View 是固定大小的陣列區，未使用的格子顯示 #N/A，Sheets 會自動展開。以上都是離線測試，這組測試尚未在原生 Google 試算表副本驗證。

## 唯讀看板

選配看板位於 dashboard 目錄。只修改 dashboard/src，執行 `node dashboard/build.mjs` 重新產生 Apps Script 檔案與示範，再執行 `node --test dashboard/tests` 和 `node dashboard/build.mjs --check`。看板依賴上述欄位標題與 Settings 鍵名，變更時請在同一版更新 dashboard/src/model.js 與測試。詳見[看板說明](dashboard.md)。

## 發布新版

兩種語言共用 [release.json](../../release.json)。同步更新語意化版號、發布日期與兩種語言的摘要。資料欄位或解讀方式改變時才遞增 schema_version。Home 會引用 Settings 的儲存格，請保留欄位名稱與順序。發布前核對兩份預覽與複製連結。既有母版只更新必要範圍，保留原網址。0.5.x 與 0.6.x 使用 schema_version 3。0.6.0 讓每位已連線成員都能開單與收件，在 Requests 末尾新增選用的 O 欄 Assigned by，空白視為 current_lead，所以舊委託與戳記不變。它更新 Rules、Team E2 與 Home B9，並修正 Requests B2 與 Jobs K2：狀態欄（Jobs J）或回報（Requests I）還空著時視為寫入中，不再提早判為 Invalid。tools/updates.json 記錄從 0.5.1 或 0.5.2 升級的片段：old 為陣列時，每個版本各對應一個舊片段；add 列出要補欄再寫入的空白格。Assigned by 不在指紋內，也不受列序檢查保護。0.5.2 開放總管承辦步驟。0.5.1 只更新公式與規則：既有 0.5.0 副本可就地替換 Requests K2、N2，Jobs C2、N2，Rules 與 Home 列序檢查文字，既有戳記仍然有效。更早的版本請保留舊表查閱，在新副本重新連接。

## Management v1

兩版範本在既有 schema 3 上增加選用的管理規則。只在 Rules A10 為 Management v1、Settings A12:A13 分別為 current_lead 及 closed_through 時啟用。既有團隊先核對原始範本與公式。管理升級應以單次批次更新處理指定範圍，絕不可對現有副本執行整份 sheets_batch。

- B12 初始引用 Team A2，交接時由候任最後寫入唯一總管代號。B13 是交接前最後一筆已結清 Jobs 列號。原列序與舊戳記不變。Jobs K 不排除總管，現任總管可承辦指派給自己的步驟。
- Settings 第 14 列起保留唯一鍵。member:代號 的值是 Active、Paused|N 或 Removed|N，N 是停派前最後一筆 Jobs 的列號。缺鍵視為 Active。不可清除歷史成員的連線欄或改代號。
- op:列號:動作:代號:參數 記錄一次操作。只追加，不重用。原生排程由本人驗證後回報。擴充動作時同步維護允許清單、參數、執行者、重試與回報規則。多方同時寫入仍須由 Agent 依規則序列化，寫前重讀、寫後核對，衝突就停止。
- Rules A16:B19 分別記錄協作成員初始化、總管首次派工、連線與重連。精靈只傳送角色、任務、巡檢週期與副本網址。舊版升級公式只放在選用附件，不得併入剪貼簿指令。
- Rules A20:B22 規範對話綁定、原生排程核對及派工提醒。測試相同代號分屬兩份副本，刪除其中一個排程後在該副本手動喚醒，確認另一份不變。舊管理副本僅能在既有規則（自 `Rules A10` 起）與目前版前 6、10 或 13 列逐格相符（片段的新舊文字視為相同）時補齊缺少的尾段。tools/updates.json 的 from 所列版本，另依該檔 逐格替換片段：舊片段須恰好出現一次，已有新片段就略過，其他情況停止。禁止覆寫既有管理資料。
- 開單沒有鎖定機制。成員先在 Requests O 填代號占列並回讀，送出前再核對一次。發布前請在測試副本讓兩位 Agent 幾乎同時開單，確認不會互相覆寫，或會停止回報。
- Team D 格式為「本次 UTC 時間 | 實際分鐘數 | 自動巡檢 UTC 時間 | OK 或 Unknown | 動作」。時間格式 YYYY-MM-DDTHH:mm:ssZ。自動時間初值為驗證啟用時間，只在自動巡檢成功或明確重啟後刷新。儀表板以讀取時間比較，無法驗證時不推測平台狀態。
- 規則來源為 tools/management.zh-TW.json 和 tools/management.en.json。執行 `node tools/management_kit.mjs zh-TW` 和 `node tools/management_kit.mjs en`，分別匯出精靈的 management.json 和 management-en.json，核對網站副本一致。片段與目前範本不符時指令會失敗，發布新版時請一併更新 tools/updates.json。修改看板後同步更新網站提供的 Code.gs.txt 與 Index.html.txt。
- 發布前在測試副本以兩個已授權 Agent 驗證停派、復工、停止與恢復巡檢、單一總管交接，並核對舊工作和補件。離線重算只驗證公式，無法驗證各平台實際執行排程。
