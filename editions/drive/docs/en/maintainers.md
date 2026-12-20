# Maintain the Google Sheets template

For normal use, [copy the published template](../../README.md). To rebuild, run these commands from editions/drive with Node.js 18+.

```sh
node tools/sheets_batch.mjs en > /tmp/agentcurve-en.json
node tools/sheets_batch.mjs zh-TW > /tmp/agentcurve-zh.json
```

Send one JSON body to Google Sheets spreadsheets.batchUpdate on a **new, empty spreadsheet** whose only tab has ID 0. Never apply it to a working copy. The script emits requests only. It does not access Google or change permissions. For a new publication update the public template IDs in release.json before generating the final bodies. Keep Home B3 blank and share the master as view-only.

The initial grid sizes are for layout. Team E, Requests A:B, J:K and N, Jobs A, C, K, L and N, Fixes J:K are open-ended MAP formulas anchored in row 2. Each formula column carries a warning-only protection, so the owner can still confirm an edit. View sorts a copy of Job ID, Request ID, Agent ID, Assignment, state and Jobs L without any reply data; Settings B11 counts stamped rows whose fingerprint no longer matches and holds every Ready step while it is above zero. Write only inputs, never whole rows. Append rows at the bottom before crossing the current grid boundary. On a private test copy, add a fifth member, submit a five-step request and verify that both IDs and statuses extend beyond the original grid. Confirm B3 never generates setup instructions for a public master.

Before release, check View in a disposable Google Sheet. Start with headers only, add exactly one job and verify all six fields in row 2. Add jobs with other states and verify each ID stays with its assignee and source after sorting. The offline workbook uses a different sort function.

## Offline regression tests

Python 3.9+, openpyxl and LibreOffice are required. The XLSX contains scalar formula seeds for the test harness. Use the native batch above to publish the dynamic version.

```sh
python3 -m venv .venv
. .venv/bin/activate
python3 -m pip install -r requirements.txt
node tools/build_mvp.mjs cases.xlsx en
python3 tools/check_mvp.py cases.xlsx
```

Choose an unused filename. Substitute zh-TW for Traditional Chinese. The check also recalculates the Agent Collaboration Protocol cases in [protocol/cases.json](../../protocol/cases.json), which the GitHub edition must pass too. Keep this copy identical to the one in the AgentCurve root. The harness also runs every correction case through the Fixes sheet and recalculates twice for row order: clean, then after a partial sort of Requests C:G, a full row sort, a sort restored by a second sort, a deleted request row, a partial sort of Jobs D:E and a deleted job row. It checks that the moved rows read Invalid, that nothing anywhere is Ready during the hold and that Home warns. The offline View is an array area of fixed size whose unused cells read #N/A; Sheets spills it natively. All of this is offline: the formulas have not yet been checked on a native Google Sheets copy by this harness.

## Read-only board

The optional board lives in dashboard/. Edit dashboard/src only, run `node dashboard/build.mjs` to regenerate the Apps Script files and the demo, then `node --test dashboard/tests` and `node dashboard/build.mjs --check`. The board reads the column headers and Settings keys above; when they change, update dashboard/src/model.js and its tests in the same release. See the [board guide](dashboard.md).

## Release a version

Both languages share [release.json](../../release.json). Update the semantic version, release date and both summaries together. Increment schema_version when record layout or interpretation changes. Keep the keys and order of Settings stable because Home references those cells. Verify both previews and copy links before release. Apply targeted edits to existing masters to preserve their URLs. Version 0.5.0 uses schema_version 3. Retain the old sheet for reference and reconnect in a new copy.

## Management v1

Keep the Rules A10 marker and Settings A12:A13 keys in sync. B12 starts as a reference to Team A2. Only a confirmed successor may replace it. B13 records the last closed Jobs row before transfer. Preserve row order, IDs, stamps and history. From Settings row 14, use unique member keys for Active, Paused|N and Removed|N and append-only operation keys for schedule changes and transfers. Verify the target's actual schedule before reporting success.

Rules A16:B19 cover setup and reconnection. A20:B22 bind a chat to a single copy and define polling and dispatch checks. Team D holds the UTC report time, interval in minutes, UTC automatic check time, OK or Unknown and action, separated by vertical bars. Use YYYY-MM-DDTHH:mm:ssZ. A manual check leaves the automatic time intact.

Run `node tools/management_kit.mjs en` and `node tools/management_kit.mjs zh-TW` to generate the website's management-en.json and management.json. After rebuilding the dashboard, sync the website's `Code.gs.txt` and `Index.html.txt`. For existing Management v1 copies, only append missing trailing rules when the rows starting at `Rules A10` match the first 6, 10 or 13 rules exactly; never overwrite existing management data. Keep migration formulas in the optional file only. Never apply a full template batch to an existing team. Use two fictional copies to verify that removing a schedule for one leaves the other untouched. Confirm role transfers and native scheduling in real agent chats before release. Offline recalculation cannot exercise the agents.
