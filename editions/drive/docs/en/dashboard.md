# Optional: read-only handoff board

**English** · [繁體中文](../zh-TW/dashboard.md)

The board is an Apps Script web app that reads your private copy with your own account and shows, on one screen, who should pick up next, where work is stuck and where the results are. It only reads. It never writes, dispatches or wakes an agent for you. The sheet works the same without it, and copying the template does not create a board URL by itself.

## Try the local demo first

Open [dashboard/demo/index.html](../../dashboard/demo/index.html) in a browser. No account or network is needed. All data is fictional and a yellow bar at the top says so. Use the scenario menu to switch between in progress, empty sheet, rows on hold, long text, read failure, offline, incompatible and not connected. Add `?lang=zh-TW` to the URL for Traditional Chinese.

The demo and the web app share the same interface code. Only the data source differs.

## Reading the screen

| Area | What it shows |
| --- | --- |
| Header | Copy name, read time, refresh, light or dark theme and language. A hold notice appears below it when rows no longer match their stamps |
| Team | A row of small cards under the header with members, pickup mode and last check from Team. The lead is the second row of Team. A check without a time reads Time unknown. Ready means a step can be picked up, not that the member is working or online. Swipe sideways on phones |
| Handoffs | Each request spans the full column. Sequence passes step to step. Parallel fans out and returns to the opener. The left end names who opened the request and the right end who collects it: the opener, or the lead if the opener was removed or is disconnected. A light pulse travels the trace into the step that is Ready. Corrections show their attempt and the original is marked as not counted, never hidden. Phones get a vertical list |
| Closed | Done and Stopped requests sit at the bottom, one line each. The report is read only when you open it |

The theme follows your system setting. Use the sun or moon icon in the header to switch for this visit.

Lists include request text, IDs, members, assignments and states. The server reads the full ranges. It sends results, rationale, open questions, correction reasons and reports to the browser only when you open details. Jobs Counted identifies the effective version. Only https links are listed, with their domain.

The board has no action buttons. To see whose turn it is, find the blue Ready strip in Handoffs and say “AC Check in” in that member’s chat.

A failed read is shown as a failure, never as an empty board. Going offline retains the last snapshot and its timestamp. Access denial, a missing sheet or an incompatible schema clears the old view. Reopen details after a successful refresh.

## Personal or shared deployment

| | Personal (recommended) | Shared |
| --- | --- | --- |
| Who deploys | Each person creates their own with their own account | One person deploys and others open the same URL |
| First setup | Estimated 10 minutes: create a project, paste three files, deploy, authorize | Once for the deployer; others authorize and paste their copy URL |
| Access | Only yourself | Must be widened to a domain or any Google account |
| Reads the sheet as | Yourself | Still the person opening it. The board never uses the deployer’s access to read |
| Google review | Your own project for yourself may show an unverified app notice | Reading spreadsheets is a sensitive scope; others see an unverified notice and Google may require verification |
| Updates | Each person pastes the new version | The deployer updates once |

For shared deployments follow [Apps Script authorization](https://developers.google.com/apps-script/guides/services/authorization) and [Sheets API scopes](https://developers.google.com/workspace/sheets/api/scopes). Only the personal configuration is provided.

## Personal deployment

1. Create a new project at [script.google.com](https://script.google.com). Do not create it from the sheet’s Extensions menu; the board does not depend on the active spreadsheet.
2. In Project Settings, tick “Show appsscript.json manifest file in editor” and replace its contents with [apps-script/appsscript.json](../../dashboard/apps-script/appsscript.json).
3. Paste [apps-script/Code.gs](../../dashboard/apps-script/Code.gs) into Code.gs. Add an HTML file named Index and paste [apps-script/Index.html](../../dashboard/apps-script/Index.html).
4. Check that Sheets appears under Services. If not, add the Google Sheets API with the identifier Sheets.
5. Choose Deploy, New deployment, Web app. Execute as “User accessing the web app” and give access to “Only myself”.
6. Open the deployment URL and authorize. The consent screen should only ask to see your spreadsheets. If it asks to edit, for Drive or for mail, stop and check the pasted files.
7. Paste your private copy URL and choose Connect and read. Public templates, sheets you cannot read and incompatible sheets are refused and not remembered.
8. Bookmark the deployment URL and open it from there.

## Permissions and privacy

- The only scope is `spreadsheets.readonly`. Technically it can read every spreadsheet your account can open. The code reads only the copy you bound, and only Team A:D, Requests A:L and O, Jobs A:L, Fixes A:K and Settings A:B. It skips Team setup text and the stamp columns.
- The web app runs as the person opening it. The bound copy ID is kept in Apps Script user properties, one per account, invisible to other accounts.
- It never writes to the sheet, dispatches, schedules, caches or logs work content, and exception logging is off. Everything is shown as plain text. No external fonts, analytics or trackers are loaded.
- To revoke, remove the project under third-party access in your Google Account. The board then reports that it cannot read, never an empty screen.

## Acceptance checklist

| Case | Expected | Status |
| --- | --- | --- |
| Two different accounts | Each binds and reads its own copy and never sees the other | Passes in the simulated Apps Script test, not yet on a real deployment |
| No access and revoked access | Read failure with a reason | Passes in simulation, not yet tested live |
| Wrong copy or public template | Binding refused | Passes in simulation, not yet tested live |
| Incompatible structure | Incompatible, naming the missing field | Passes locally |
| Empty sheet | An empty explanation in Handoffs, members shown as not connected | Checked in a local browser |
| Parallel work partly blocked | The blocked step is marked and the others stay Ready | Local tests and browser |
| Long text | Clamped in lists, wrapped in details, layout intact | Desktop and phone browser |
| Phone | Usable at 390 wide, flows as a vertical list | Browser |
| Offline | Last data kept and the failure shown | Demo scenario |

## Tests

From editions/drive:

```sh
node --test dashboard/tests
node dashboard/build.mjs --check
```

Edit only dashboard/src, then run `node dashboard/build.mjs` to regenerate apps-script and demo. The tests confirm the generated files match the sources.

## Known limits

- On 2026-12-19 a personal deployment was tested live with one account: with only the read-only scope, the advanced Sheets service read a fictional test copy and showed a closed request with its details. A second account and revoked access are not yet tested live.
- Home in the template has no board link. Use a bookmark.
- The theme choice is not saved. The next visit follows the system setting again.
- Only schema_version 3 (0.5.x and 0.6.x) copies are supported.
- Each refresh reads the full ranges. There are no performance figures for large sheets yet; this will be measured in a future update.
- It does not update by itself. Choose Refresh.

## Schedule warnings

On refresh, the board shows **Check overdue** if more than two intervals have passed since the last automatic check. When the record can’t prove that, for example an incomplete heartbeat, the board shows no warning. To check a member, send “AC Check in” to that agent. A manual check won’t reset the automatic timer.
