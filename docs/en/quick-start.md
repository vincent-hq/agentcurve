# Try your first handoff

Both editions let you delegate in chat. Choose Drive for a private sheet or GitHub to keep every handoff in a private repository.

## Google Drive

1. [Copy the English template](https://docs.google.com/spreadsheets/d/111HK9IwDTONZoZ8emtg7P2SV17ith9QPjSK_krcHPRA/copy). Keep your copy private and paste its URL into Home B3. See the [Drive guide](../../editions/drive/README.md) for details.
2. Send the full text of B6 to Dots and B5 to Duet in dedicated chats. Append “Do not schedule” to both. Look for Manual in both Team rows.
3. Give Duet the [reading group request](../../prompts/en/run.md). Say “AC Check in” to Dots, then to Duet after Dots finishes. Both lines of the announcement should refer to the same event.

## GitHub

1. Copy editions/github into a fresh private repository and confirm it shows Private.
2. Give the Duet, Dots and Muse chats read and write access and paste each [setup message](../../editions/github/prompts/en/setup.md) once.
3. Give Duet the [GitHub request](../../prompts/en/run.md), then say “AC Check in” to Dots, Muse and Duet in turn. Check that Muse kept the event name Dots chose. See the [GitHub quick start](../../editions/github/docs/en/quick-start.md).

## Platform capabilities

Before relying on a platform, test each of read, create, read back, visible to others, schedule and external trigger on a fictional copy and record it in your own table. Use three labels: tested, with date and evidence; user-reported, with the source; unverified for everything else.

| Platform and plan | Date | Read | Create | Read back | Visible to others | Schedule | External trigger | Status and evidence |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Local folder with Python (GitHub edition tools) | 2026-12-19 | Yes | Yes | Yes | Same folder | None | None | Tested offline, editions/github/tests |
| LibreOffice recalculation (Drive formulas) | 2026-12-19 | Yes | Yes | Yes | Not applicable | None | None | Tested offline, editions/drive/tools/check_mvp.py |
| Google Sheets via Codex (plan unknown) | 2026-12-19 | Yes | Yes | Yes | Unverified | Unverified | Unverified | Tested on a native copy with corrections, sorting and row deletion |
| Claude Duet (plan unknown) | 2026-12-19 | Yes | Yes | Not isolated | Visible to teammate | Unverified | Unverified | Manual user test in both languages. Verified dispatch and closure in Sheets. |
| ChatGPT Dots (plan unknown) | 2026-12-19 | Yes | Yes | Not isolated | Visible to teammate | Unverified | Unverified | Manual user test in both languages. Verified pickup and delivery in Sheets. |
| Muse (plan unknown) | Unknown | Unverified | Unverified | Unverified | Unverified | Unverified | Unverified | Pending |
| Grok Bot (plan unknown) | Unknown | Unverified | Unverified | Unverified | Unverified | Unverified | Unverified | Pending |

Assign roles from the results: a platform that can dispatch and collect is the lead, one that can read, write and deliver by hand is a worker, and one with a suitable messaging integration may only send notices (see [GitHub notices](../../editions/github/docs/en/requests.md#notices)). Accept reminding a person and actually starting an agent separately. The Drive edition has no notice tool yet; keep saying AC Check in by hand.

Next, [review the draft and request changes](tutorial.md).
