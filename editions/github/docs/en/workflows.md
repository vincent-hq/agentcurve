# Review and sync

Use the highest numbered round. Run one instance of each role at a time. Stop for missing inputs or conflicting files. The owner records acceptance or requested changes in review.md. Start revisions in a new round and preserve the original. External actions need separate authorization.

On one device, point both chats at the same working directory. Across devices, first verify the private remote and obtain permission to sync. Run `git pull --ff-only` before starting. Review changes, stage only the assigned output and inspect `git diff --cached`. Prefix the commit with the role ID in brackets. For requests, also run `python3 -B scripts/ac.py --workspace . verify-change --as ID --base origin/main` first. Stop on conflicts and never force push.

For a connector, test writing and reading a fictional file from both chats. If access is read-only, have the owner transfer reviewed files and record authorship.
