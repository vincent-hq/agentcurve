# Quick start

Try a fictional request: Duet dispatches, Dots designs, Muse reviews and Duet reports back. You only talk in your chats.

## 1. Create a private repository

Copy the contents of the GitHub edition folder, including .gitignore, into a fresh private repository and confirm GitHub shows Private. The default roster already has duet (lead), dots and muse, all set to manual check-ins.

## 2. Connect your assistants

Give three AI chats read and write access to this private repository. They can be different platforms or three chats on one platform. Paste the matching [setup message](../../prompts/en/setup.md) into each chat and wait until each confirms it can read and write the workspace. If a tool can only search files, it will say so and you hand files over for that member.

## 3. Delegate

Tell Duet:

> Duet, have Dots give our Friday lunchtime reading group a new name and draft the copy for a one-page site, then have Muse review it and keep that exact name, and bring me the result. Keep the date and sign-up link undecided. Drafts only, do not publish.

Then send “AC Check in” by itself to Dots, then Muse, so each does its step. Finally send “AC Check in” to Duet to collect and reply in your chat.

## Follow progress

Ask Duet at any time. Or open the repository: requests/ holds requests, outputs/ each member’s deliveries and reports/ Duet’s reports. Check that Muse kept the event name Dots chose and that the date and link are still undecided.

Next: [add members or change grants](requests.md), [set up wake-ups](wake.md), [round-by-round relay (advanced)](relay.md).
