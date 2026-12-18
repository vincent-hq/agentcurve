# Security

**English** · [繁體中文](SECURITY.zh-TW.md)

Use a fresh private repository for real work. Anyone with read access may see the entire history. Keep credentials outside Git and grant each tool only the access it needs. The roster grants and tools limit only what goes through them. They cannot authenticate authors or replace GitHub permissions. Members sharing one credential are one identity to GitHub. Keep the template free of workflows and give any automation its own least-privilege identity. See [Permissions](docs/en/permissions.md). Review generated files before opening or running them.

For sensitive reports use GitHub's private vulnerability reporting under Security if available. Otherwise request a private contact via an Issue without disclosing details. Never post secrets. Revoke exposed credentials immediately.
