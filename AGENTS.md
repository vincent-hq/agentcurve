# AgentCurve 維護規則

- 根目錄維護共用導覽、授權與語系。兩版須能單獨複製。editions/github/AGENTS.md 適用於使用者的私人團隊副本。
- README.md 為英文，README.zh-TW.md 為繁體中文。同步維護 docs 與 prompts 的同名主題。日文完成前不顯示選項。欄位、狀態、代號保留英文。
- 只用虛構資料。提交前逐檔檢查差異、連結、作者信箱、敏感資訊和產物。禁止提交私人工作區與憑證。
- 依 [Drive 維護者指南](editions/drive/docs/zh-TW/maintainers.md) 建置並重算測試。在 editions/github 執行 python3 -B scripts/check.py --public 和 python3 -B -m unittest discover tests。修改 protocol 後執行 python3 -B agent-collaboration-protocol/check_copies.py。最後執行 git diff --cached --check。
