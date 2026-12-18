# Maintain the Google Sheets template

For normal use, [copy the published template](../../README.md). To rebuild, run these commands from editions/drive with Node.js 18+.

```sh
node tools/sheets_batch.mjs en > /tmp/agentcurve-en.json
node tools/sheets_batch.mjs zh-TW > /tmp/agentcurve-zh.json
```

Send one JSON body to Google Sheets spreadsheets.batchUpdate on a **new, empty spreadsheet** whose only tab has ID 0. Never apply it to a working copy. The script emits requests only. It does not access Google or change permissions. For a new publication update the public template IDs in release.json before generating the final bodies. Keep Home B3 blank and share the master as view-only.

The initial grid sizes are for layout. Team E, Requests A:B and J:K, Jobs A, C and K are open-ended MAP formulas anchored in row 2. Write only inputs, never whole rows. Append rows at the bottom before crossing the current grid boundary. On a private test copy, add a fifth member, submit a five-step request and verify that both IDs and statuses extend beyond the original grid. Confirm B3 never generates setup instructions for a public master.

## Offline regression tests

Python 3.9+, openpyxl and LibreOffice are required. The XLSX contains scalar formula seeds for the test harness. Use the native batch above to publish the dynamic version.

```sh
python3 -m venv .venv
. .venv/bin/activate
python3 -m pip install -r requirements.txt
node tools/build_mvp.mjs cases.xlsx en
python3 tools/check_mvp.py cases.xlsx
```

Choose an unused filename. Substitute zh-TW for Traditional Chinese. The check also recalculates the shared handoff cases in [protocol/cases.json](../../protocol/cases.json), which the GitHub edition must pass too. Keep this copy identical to the one in the AgentCurve root.

## Release a version

Both languages share [release.json](../../release.json). Update the semantic version, release date and both summaries together. Increment schema_version when record layout or interpretation changes. Keep the keys and order of Settings stable because Home references those cells. Verify both previews and copy links before release. Apply targeted edits to existing masters to preserve their URLs.
