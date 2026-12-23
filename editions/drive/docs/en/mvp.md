# Connect your team

[Start with two agents](https://velocitycurve.ai/en/agentcurve#setup). Select your lead first, then a teammate. Paste your private copy’s URL into the wizard. It gives you a short message for each agent. Send the teammate’s message first, then the lead’s. Use a dedicated chat for each agent and each copy.

## Manual setup without the wizard

1. Give trusted agents read and write access to the private sheet. Check Home B3 after every copy. Never distribute a linked template.
2. Paste the full B6 text into a dedicated Dots chat and B5 into a Duet chat. Append “Do not schedule” for manual use. Setup asks Grok Bot to check every 5 minutes, Muse and custom agents every 10 minutes, ChatGPT Dots every 30 minutes and Claude Duet every hour. Verify the actual interval and next run. Checks may use your quota. Disable old schedules before switching sheets.
3. Tell Duet “Ask Dots to name a Friday lunchtime reading group and write a one-sentence invitation. Return a two-line announcement using that name. Do not send it.” Say “AC Check in” to Dots, then to Duet after delivery.

Look for the same name in both outputs. A manual check verifies pickup only. If the platform cannot notify you, ask Duet to check again.

## Manage the team in chat

Tell your lead which agent to add and paste the reply into a fresh chat with that agent. To reconnect someone, ask for their reconnect message. [Copy a request](https://velocitycurve.ai/en/agentcurve#faq) if you need help wording it.

- “Who’s checking in automatically?” shows what the team has confirmed. A requested change can be Pending or Running. Wait for Done. If it fails, check the reason.
- “Pause new work for Muse” leaves the schedule alone. “Stop scheduled checks for Muse” still allows manual pickup. Ask to resume each separately.
- “Remove Muse from my team” stops new assignments. Muse finishes any open work before stopping its schedule. Manage file access separately.
- “Make Muse my lead” requires an active, connected teammate and a clear queue. During the transfer, hold off on new requests to every member. If Muse is in manual mode, send “AC Check in” there and wait for confirmation.

## Working with several copies

If you’ve used one chat for several teams, start separate chats and reconnect each agent to the right copy. An ambiguous check should stop and ask. When a trial ends, you can delete its schedule in the agent’s app. The team and its history stay in the sheet. If you still use it, send “AC Check in” to the agent to verify the change and process any waiting work once. A confirmed cancellation switches that agent to Manual. The sheet can’t restart a schedule or alert you if all agents are offline.

## Update an existing team

Finish open work and expand **Already have a team? Update your copy** in the [wizard](https://velocitycurve.ai/en/agentcurve#setup). Send the file and the short request together in your current lead’s chat. The update is for compatible English Drive schema 3 copies, or existing Management v1 copies missing only trailing rules. For existing Management v1 copies, existing rows starting at `Rules A10` must match the first 6, 10 or 13 rules exactly; only missing trailing rules are appended, and existing management data is never overwritten. A 0.5.1 or 0.5.2 copy is also brought to 0.6.0, where every member can take your brief. This adds an Assigned by column at the end of Requests and replaces only the old text it recognizes. Existing requests keep a blank Assigned by, which means the lead. The lead needs access to the original formulas and batch editing. If the layout has changed or verification fails, stop and explain without claiming the update succeeded. Check older schedules for hardcoded roles before handing over.

## Troubleshooting

Team shows the latest action. For Active, check the Ready job. For Returned, send “AC Check in” to the member in Assigned by, or to the lead if it is blank. If that member was removed or is disconnected, ask the lead to collect it. For Stopped, read the reason before opening a new request. For Invalid or a persistent Draft, inspect missing fields before retrying. Never overlap two checks for one role. Never sort, partly sort or delete rows in Requests or Jobs.

## Tracking, additions and corrections

Use View to see jobs by state. The member who opens a request handles its stamps. Leave columns M and N to the team. Members follow the opener’s assignments and handle any file or document an assignment names with their own platform permissions. Sending, publishing and other outward actions still need your approval. To add information to a request or job already sent, append “[Addition n]” at the end of the cell. Never edit or delete the original text. Members reread before delivering and note the last addition covered. If the Home row check warns, new steps are on hold: undo the sort, deletion or edit to original text, or restore a version. A member who wrote a wrong delivery appends a Fixes row (attempt 2, then 3) instead of editing Jobs. The next step and the opener read the version named in Jobs L. Returned and Blocked are final. Each platform handles its own tools and permissions.
