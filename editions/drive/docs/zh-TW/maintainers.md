# 維護 Google 試算表範本

一般使用者請[直接複製範本](../../README.zh-TW.md)。重建母版時，請在 editions/drive 目錄用 Node.js 18 以上執行以下指令。

```sh
node tools/sheets_batch.mjs zh-TW > /tmp/agentcurve-zh.json
node tools/sheets_batch.mjs en > /tmp/agentcurve-en.json
```

每份 JSON 對應一次 Google Sheets spreadsheets.batchUpdate。請只套用到**唯一分頁 ID 為 0 的全新空白試算表**，勿套用到工作副本。腳本只產生請求內容，不會連線或變更權限。若換發母版，請先更新release.json 中的公開範本 ID。Home B3 留白，母版只開放檢視。

初始列數用於排版。Team E、Requests A:B 與 J:K、Jobs A、C、K 的 MAP 公式位於第 2 列，會自動延伸。只填輸入欄，勿整列寫入。若空列不足，先在分頁底部加列。在測試副本新增第五位成員與五步驟委託，確認超過原始列數後仍能取得編號與狀態。確認將公開母版網址貼入 B3 時不會產生可用的設定指令。

## 本機回歸測試

需要 Python 3.9 以上、openpyxl 和 LibreOffice。XLSX 只提供本機測試用的單列公式。發布動態版本請使用上方的原生試算表請求。

```sh
python3 -m venv .venv
. .venv/bin/activate
python3 -m pip install -r requirements.txt
node tools/build_mvp.mjs cases.xlsx zh-TW
python3 tools/check_mvp.py cases.xlsx
```

請用未占用的檔名。測英文時將 zh-TW 換成 en。檢查也會重算 [protocol/cases.json](../../protocol/cases.json) 的共用交接案例，GitHub 版必須通過同一批案例。請讓這份副本與 AgentCurve 根目錄的版本保持一致。

## 發布新版

兩種語言共用 [release.json](../../release.json)。同步更新語意化版號、發布日期與兩種語言的摘要。資料欄位或解讀方式改變時才遞增 schema_version。Home 會引用 Settings 的儲存格，請保留欄位名稱與順序。發布前核對兩份預覽與複製連結。既有母版只更新必要範圍，保留原網址。
