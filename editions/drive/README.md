# AgentCurve for Google Drive · MVP 0.3

**English** · [繁體中文](README.zh-TW.md)

Dispatch work through Claude Duet. Connect ChatGPT Dots, Muse or Grok Bot as needed. A private Google Sheet holds the handoffs. No bound Apps Script is required.

## Build a blank workbook

Start in this edition’s directory with Node.js 18+ and Python 3.9+. The optional final check needs LibreOffice with soffice available.

```sh
python3 -m venv .venv
. .venv/bin/activate
python3 -m pip install -r requirements.txt
node tools/build_mvp.mjs team.xlsx en
python3 tools/check_mvp.py team.xlsx
```

Choose an unused filename. Omit en for Traditional Chinese. Convert the workbook to a private Google Sheet, enter its URL in Home B3 and [connect the team](docs/en/mvp.md).

Home generates prompts. Team records check-ins. Rules defines who writes where. Requests holds 24 requests with up to three Jobs each. Keep the row order and start a fresh sheet when full.

Local tests cover sequential and parallel handoffs. A user reported successful publishing after Duet drafted copy, Dots produced an image and the user confirmed through the platform. Background scheduling across all four platforms remains unverified.
