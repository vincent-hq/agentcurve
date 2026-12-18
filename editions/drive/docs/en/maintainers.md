# Maintainer guide · generate a blank template

Start in this edition’s directory with Node.js 18+ and Python 3.9+. The optional final check needs LibreOffice with soffice available.

```sh
python3 -m venv .venv
. .venv/bin/activate
python3 -m pip install -r requirements.txt
node tools/build_mvp.mjs team.xlsx en
python3 tools/check_mvp.py team.xlsx
```

Run from editions/drive with an unused filename. Convert the output to Google Sheets. Verify that Home B3 is blank, Team contains all four roles and no requests contain work. Keep the template read-only and test in a separate private copy.
