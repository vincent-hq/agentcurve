"""Offline consistency checks. No network, writes, or identity verification."""
import argparse
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ID = r"[a-z][a-z0-9-]*"
ARTIFACT = r"[a-z0-9][a-z0-9-]*\.(?:md|html|txt)"
PATH = r"tasks/\*/r\*/(" + ARTIFACT + ")"
LINK = re.compile(r"\]\(([^)\s]+)\)")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def check(root, public=False):
    root = root.resolve()

    def read(name):
        return (root / name).read_text(encoding="utf-8")

    config = json.loads(read("config/owner.json"))
    require(isinstance(config, dict) and all(
        isinstance(config.get(k), str) and config[k].strip()
        for k in ("owner", "timezone", "language", "sync")
    ), "Incomplete owner configuration")
    roster = json.loads(read("agents/roster.json"))
    require(isinstance(roster, list) and roster, "Missing roster")
    ids = {config["owner"]}
    outputs = set()
    for member in roster:
        require(isinstance(member, dict), "Invalid member")
        actor = member.get("id")
        require(isinstance(actor, str) and re.fullmatch(ID, actor)
                and actor not in ids, "Invalid or duplicate member id")
        ids.add(actor)
        paths = member.get("can_write")
        require(member.get("role") and isinstance(paths, list) and paths,
                "Missing role or output paths")
        for path in paths:
            match = isinstance(path, str) and re.fullmatch(PATH, path)
            require(match and match[1] not in {"brief.md", "review.md"} | outputs,
                    "Invalid, reserved or overlapping output")
            outputs.add(match[1])

    for item in (root / "tasks").iterdir():
        if item.name == "README.md":
            continue
        require(not public, "Remove task data from public template")
        require(item.is_dir() and re.fullmatch(ID, item.name), "Invalid task id")
        for folder in item.iterdir():
            require(re.fullmatch(r"r[1-9][0-9]*", folder.name)
                    and (folder / "brief.md").is_file(), "Expected rN/brief.md")
            for file in folder.iterdir():
                require(file.is_file() and re.fullmatch(ARTIFACT, file.name)
                        and file.read_text(encoding="utf-8").strip(),
                        "Invalid or empty task file")

    for name in ("AGENTS.md", "SETUP.md", "README.md", "README.zh-TW.md",
                 "USER.md", "pm/priorities.md", "knowledge/feedback.md",
                 "examples/first-relay/brief.md", "examples/vibe-coder/brief.md"):
        require(read(name).strip(), f"Missing content in {name}")
    for directory in (root, root / "docs", root / "templates"):
        docs = directory.glob("*.md") if directory == root else directory.rglob("*.md")
        for doc in docs:
            for target in LINK.findall(doc.read_text(encoding="utf-8")):
                if target.startswith(("https://", "http://", "#", "mailto:")):
                    continue
                dest = (doc.parent / target.split("#")[0]).resolve()
                require(root in dest.parents and dest.exists(), f"Broken link in {doc.name}")

    if public:
        for path in root.rglob("*"):
            rel = path.relative_to(root)
            if rel.parts[0] == ".git":
                continue
            require(not path.is_symlink(), "Unexpected symlink")
            if path.is_dir():
                continue
            require(path.suffix in {".md", ".json", ".py", ".yml"}
                    or str(rel) in {"LICENSE", ".gitignore"}, "Unexpected file type")
            if rel.parts[0] in {"examples", "decisions", "pm", "knowledge", "agents", "config"}:
                require(str(rel) in {"examples/first-relay/brief.md", "examples/vibe-coder/brief.md",
                        "decisions/README.md", "pm/priorities.md", "knowledge/feedback.md",
                        "agents/roster.json", "config/owner.json"}, "Unexpected workspace file")
            data = read(rel)
            require(not re.search(r"-----BEGIN [A-Z ]*PRIVATE KEY-----|github_pat_[\w]{20,}|ghp_\w{30,}|/Users/[\w.-]+/", data),
                    "Possible credential or local path")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--public", action="store_true", help="Check a clean release copy")
    try:
        check(ROOT, cli.parse_args().public)
    except (ValueError, OSError) as error:
        cli.exit(1, f"Check failed: {error}\n")
    print("Checks passed")
