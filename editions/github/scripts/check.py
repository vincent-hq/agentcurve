"""Offline consistency checks. No network, writes, or identity verification."""
import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import workflow  # noqa: E402
from workspace import JOB, REPAIR, REQUEST, report_problem, validate_roster  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
ID = r"[a-z][a-z0-9-]*"
ARTIFACT = r"[a-z0-9][a-z0-9-]*\.(?:md|html|txt)"
LINK = re.compile(r"\]\(([^)\s]+)\)")
PROTOCOL_DIRS = ("requests", "outputs", "reports")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def check_protocol(root, roster, public):
    """Every request, delivery and report must belong together and read as a valid state."""
    def load(path):
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, UnicodeDecodeError):
            raise ValueError("Unreadable " + str(path.relative_to(root)))
        require(isinstance(data, dict), "Expected an object in " + str(path.relative_to(root)))
        return data

    requests, expected = {}, set()
    for name in PROTOCOL_DIRS:
        folder = root / name
        if not folder.exists():
            continue
        require(folder.is_dir() and not folder.is_symlink(), "Invalid folder " + name)
        for path in folder.rglob("*"):
            rel = str(path.relative_to(root))
            require(not path.is_symlink(), "Unexpected symlink " + rel)
            if path.is_dir() or rel == name + "/README.md":
                continue
            require(not public, "Remove request data from public template")
    folder = root / "requests"
    for path in sorted(folder.glob("*")) if folder.is_dir() else []:
        if path.name == "README.md":
            continue
        require(path.suffix == ".json" and REQUEST.fullmatch(path.stem), "Invalid request file " + path.name)
        request = load(path)
        require(request.get("id") == path.stem, "Request ID does not match " + path.name)
        requests[path.stem] = request
    for rid, request in requests.items():
        replies = []
        for job in workflow.job_list(request):
            rel = "outputs/%s/%s.json" % (job.get("agent"), job.get("id"))
            target = root / rel
            expected.add(rel)
            reply = load(target) if re.fullmatch(ID, str(job.get("agent"))) and target.is_file() else None
            if reply is not None and reply.get("agent") not in (None, job.get("agent")):
                reply = dict(reply, reply_id=None)
            replies.append(reply)
        report_path = root / "reports" / (rid + ".json")
        report = None
        if report_path.is_file():
            try:
                report = json.loads(report_path.read_text(encoding="utf-8"))
            except (json.JSONDecodeError, UnicodeDecodeError):
                report = {"unreadable": True}
            reason = report_problem(report, rid)
            require(not reason, "reports/%s.json is damaged (%s). %s" % (rid, reason, REPAIR % ("reports/%s.json" % rid)))
        progress, _, states = workflow.evaluate(request, replies, roster, report)
        require(progress not in ("Invalid", "Empty"),
                "%s is %s (jobs: %s). Stop and ask the owner." % (rid, progress, ", ".join(states)))
    for path in (root / "outputs").rglob("*.json") if (root / "outputs").is_dir() else []:
        rel = path.relative_to(root).as_posix()
        require(rel in expected, "Delivery without a matching job: " + rel)
    for path in (root / "reports").glob("*") if (root / "reports").is_dir() else []:
        require(path.name == "README.md" or (path.suffix == ".json" and path.stem in requests),
                "Report without a matching request: " + path.name)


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
    validate_roster(roster, config["owner"])
    example = root / "examples/team/roster.json"
    if example.is_file():
        validate_roster(json.loads(example.read_text(encoding="utf-8")), config["owner"])
    check_protocol(root, roster, public)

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
    for directory in (root, root / "docs", root / "templates", root / "requests", root / "outputs",
                      root / "reports", root / "prompts"):
        if not directory.is_dir():
            continue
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
            if rel.parts[0] in {"examples", "decisions", "pm", "knowledge", "agents", "config",
                                "requests", "outputs", "reports", "protocol"}:
                require(rel.as_posix() in {"examples/first-relay/brief.md", "examples/vibe-coder/brief.md",
                        "examples/team/roster.json", "examples/team/plan.json",
                        "decisions/README.md", "pm/priorities.md", "knowledge/feedback.md",
                        "agents/roster.json", "config/owner.json", "protocol/cases.json",
                        "requests/README.md", "outputs/README.md", "reports/README.md"},
                        "Unexpected workspace file")
            data = read(rel)
            require(not re.search(r"-----BEGIN [A-Z ]*PRIVATE KEY-----|github_pat_[\w]{20,}|ghp_\w{30,}|/Users/[\w.-]+/", data),
                    "Possible credential or local path")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--public", action="store_true", help="Check a clean release copy")
    try:
        check(ROOT, cli.parse_args().public)
    except (ValueError, OSError) as error:  # Refused is a ValueError
        cli.exit(1, f"Check failed: {error}\n")
    print("Checks passed")
