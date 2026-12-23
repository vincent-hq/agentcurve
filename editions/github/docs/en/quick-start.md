# Quick start

Start with two agents on a fictional request: **Duet** (lead) dispatches, **Dots** (worker) drafts, and Duet reports back. You only talk in your chats. **Muse** remains in the default roster as an optional worker you can add later.

## 1. Create a private repository

Copy the contents of the GitHub edition folder, including .gitignore, into a fresh private repository and confirm GitHub shows Private. The default roster includes `duet` (lead), `dots` (worker) and optional `muse` (worker), all set to manual check-ins.

## 2. Connect your assistants

Give two AI chats (**Duet** and **Dots**) read and write access to this private repository. They can be different platforms or two chats on one platform. Paste the matching [setup message](../../prompts/en/setup.md) into each chat and wait until each confirms it can read and write the workspace. If a tool can only search files, it will say so and you hand files over for that member.

To include optional member **Muse**, connect a third chat with the optional Muse setup message in the same file.

## 3. Delegate

Tell Duet:

> Duet, have Dots give our Friday lunchtime reading group a new name and draft the copy for a one-page site, then bring me the result. Keep the date and sign-up link undecided. Drafts only, do not publish.

Then send “AC Check in” by itself to Dots so it does its step. Finally send “AC Check in” to Duet to collect and reply in your chat.

*Optional review step with Muse:* If you connected Muse, ask Duet to add a review step where Muse reviews Dots’s draft and keeps the exact name Dots chose. Then send “AC Check in” to Dots, Muse and Duet in turn.

You can also brief Dots directly in its own chat. Dots then opens the request, assigns the steps, and collects and reports it there.

## Follow progress

Ask Duet, or whichever member you gave the brief to, at any time. Or open the repository: requests/ holds requests, outputs/ each member’s deliveries and reports/ the final reports. Check that the event name Dots chose is preserved and that the date and link are still undecided.

Next: [add members or change grants](requests.md), [set up wake-ups](wake.md), [round-by-round relay (advanced)](relay.md).
