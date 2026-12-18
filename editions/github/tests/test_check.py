import json
import shutil
import tempfile
import unittest
from pathlib import Path

from scripts.check import ROOT, check


class WorkspaceTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        for name in ("docs", "templates", "examples", "prompts", "protocol", "requests", "outputs", "reports"):
            shutil.copytree(ROOT / name, self.root / name)
        for name in ("README.md", "README.zh-TW.md", "SETUP.md", "CONTRIBUTING.md",
                     "SECURITY.md", "SECURITY.zh-TW.md", "CONTRIBUTING.zh-TW.md",
                     "AGENTS.md", "LICENSE", "USER.md", "pm/priorities.md",
                     "knowledge/feedback.md", "decisions/README.md", "tasks/README.md"):
            path = self.root / name
            path.parent.mkdir(exist_ok=True)
            path.write_bytes((ROOT / name).read_bytes())
        (self.root / "config").mkdir()
        (self.root / "config/owner.json").write_text(json.dumps(dict(
            owner="owner", language="en", timezone="UTC", sync="local")))
        (self.root / "agents").mkdir()
        self.roster = self.root / "agents/roster.json"
        self.agent = dict(id="a", role="planner", can_write=["tasks/*/r*/plan.md"])
        self.roster.write_text(json.dumps([self.agent]))

    def test_template(self):
        check(self.root, public=True)

    def test_reserved_and_unsafe_paths(self):
        for name in ("brief.md", "review.md", "../other.md", "*"):
            self.agent["can_write"] = ["tasks/*/r*/" + name]
            self.roster.write_text(json.dumps([self.agent]))
            with self.assertRaises(ValueError):
                check(self.root)

    def test_conflicting_roles(self):
        for other in (dict(self.agent, id="b"), dict(self.agent, can_write=["tasks/*/r*/b.md"])):
            self.roster.write_text(json.dumps([self.agent, other]))
            with self.assertRaises(ValueError):
                check(self.root)

    def test_growing_team_and_repeat_delivery(self):
        members = [dict(id=f"role-{i}", role="helper", can_write=[f"tasks/*/r*/step-{i}.md"])
                   for i in range(1, 9)]
        members[0]["can_write"].append("tasks/*/r*/revision.md")
        self.roster.write_text(json.dumps(members))
        check(self.root)
        members[-1]["can_write"].append("tasks/*/r*/revision.md")
        self.roster.write_text(json.dumps(members))
        with self.assertRaises(ValueError):
            check(self.root)

    def test_round(self):
        folder = self.root / "tasks/demo/r1"
        folder.mkdir(parents=True)
        with self.assertRaises(ValueError):
            check(self.root)
        (folder / "brief.md").write_text("Demo")
        check(self.root)
        with self.assertRaises(ValueError):
            check(self.root, public=True)

    def test_link(self):
        (self.root / "README.md").write_text("[missing](nothing.md)")
        with self.assertRaises(ValueError):
            check(self.root)

    def test_release_rejects_local_data(self):
        (self.root / ".env").write_text("sample")
        with self.assertRaises(ValueError):
            check(self.root, public=True)
