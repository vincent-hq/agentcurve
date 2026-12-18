# AgentCurve for Google Drive · MVP 0.3

[English](README.md) · **繁體中文**

用私人 Google 試算表傳遞委託，免綁 Apps Script。Claude Duet 擔任總管，可按需要接上 ChatGPT Dots、Muse 或 Grok Bot。各角色需能讀寫同一張表。

## 建置空白範本

從本版目錄執行。需要 Node.js 18 以上與 Python 3.9 以上。最後一行是選用的公式驗證，需要 LibreOffice 的 soffice。

```sh
python3 -m venv .venv
. .venv/bin/activate
python3 -m pip install -r requirements.txt
node tools/build_mvp.mjs team.xlsx
python3 tools/check_mvp.py team.xlsx
```

請使用新檔名，避免覆蓋現有檔案。將 team.xlsx 匯入 Google 試算表，轉成原生格式並限制存取。把新網址填入 Home 的 B3，照[首次設定與接力教學](docs/zh-TW/mvp.md)試一次。

Home 產生設定指令，Team 記錄巡檢，Rules 定義各角色的讀寫順序，Requests 保存 24 筆委託，Jobs 每單最多三棒。請勿排序、重用舊列或讓同一角色同時巡檢。換表前先停用舊排程。

順序與平行流程已通過本機公式測試。使用者曾回報 Duet 撰稿、Dots 產圖，經平台原生權限確認後發布成功。尚未完整驗證四個平台的背景排程。
