# 維護者指南 · 產生空白範本

從本版目錄執行。需要 Node.js 18 以上與 Python 3.9 以上。最後一行是選用的公式驗證，需要 LibreOffice 的 soffice。

```sh
python3 -m venv .venv
. .venv/bin/activate
python3 -m pip install -r requirements.txt
node tools/build_mvp.mjs team.xlsx
python3 tools/check_mvp.py team.xlsx
```

請從 editions/drive 執行，使用未占用的檔名。將結果轉為 Google 試算表，確認 Home 的 B3 留白、Team 有四位成員、沒有實際委託。供人複製的母版請設為唯讀，並另外用私人副本測試。
