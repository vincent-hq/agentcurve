# 維護 Google 試算表範本

一般使用者請[直接複製範本](../../README.zh-TW.md)。重建母版時，請在 editions/drive 目錄用 Node.js 18 以上執行以下指令。

```sh
node tools/sheets_batch.mjs zh-TW > /tmp/agentcurve-zh.json
node tools/sheets_batch.mjs en > /tmp/agentcurve-en.json
```

每份 JSON 對應一次 Google Sheets spreadsheets.batchUpdate。請只套用到**唯一分頁 ID 為 0 的全新空白試算表**，勿套用到工作副本。腳本只產生請求內容，不會連線或變更權限。若換發母版，請先更新release.json 中的公開範本 ID。Home B3 留白，母版只開放檢視。

初始列數用於排版。Team E、Requests A:B、J:K 與 N、Jobs A、C、K、L 與 N、Fixes J:K 的 MAP 公式位於第 2 列，會自動延伸。每個公式欄都有僅警告的保護，本人仍可確認後修改。View 依狀態排序並複製 Job ID、Request ID、Agent ID、Assignment、狀態與 Jobs L，不含任何回覆內容。Settings B11 計算戳記與指紋不符的列數，大於 0 時所有 Ready 步驟暫停放行。只填輸入欄，勿整列寫入。若空列不足，先在分頁底部加列。在測試副本新增第五位成員與五步驟委託，確認超過原始列數後仍能取得編號與狀態。確認將公開母版網址貼入 B3 時不會產生可用的設定指令。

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

請用未占用的檔名。測英文時將 zh-TW 換成 en。檢查也會重算 [protocol/cases.json](../../protocol/cases.json) 的 Agent 協作協議案例，GitHub 版必須通過同一批案例。請讓這份副本與 AgentCurve 根目錄的版本保持一致。測試也會用 Fixes 分頁跑完所有補件案例，並為列序重算兩次：先是原狀，再套用只排序 Requests C:G、整列排序、排序後再排回、刪除委託列、只排序 Jobs D:E 與刪除步驟列。確認被移動的列成為 Invalid、暫停期間沒有任何 Ready，且 Home 出現警告。離線 View 是固定大小的陣列區，未使用的格子顯示 #N/A，Sheets 會自動展開。以上都是離線測試，這組測試尚未在原生 Google 試算表副本驗證。

## 唯讀看板

選配看板位於 dashboard 目錄。只修改 dashboard/src，執行 `node dashboard/build.mjs` 重新產生 Apps Script 檔案與示範，再執行 `node --test dashboard/tests` 和 `node dashboard/build.mjs --check`。看板依賴上述欄位標題與 Settings 鍵名，變更時請在同一版更新 dashboard/src/model.js 與測試。詳見[看板說明](dashboard.md)。

## 發布新版

兩種語言共用 [release.json](../../release.json)。同步更新語意化版號、發布日期與兩種語言的摘要。資料欄位或解讀方式改變時才遞增 schema_version。Home 會引用 Settings 的儲存格，請保留欄位名稱與順序。發布前核對兩份預覽與複製連結。既有母版只更新必要範圍，保留原網址。0.5.0 使用 schema_version 3。舊表保留查閱，請在新副本重新連接。
