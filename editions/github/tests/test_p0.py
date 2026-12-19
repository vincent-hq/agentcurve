"""P0 regression tests: closing authorisation, damaged reports, corrections and notices."""
import contextlib
import io
import json
import subprocess
import sys
import unittest
from pathlib import Path

from scripts.check import ROOT, check
from test_ops import GIT, snapshot, standalone_copy

sys.path.insert(0, str(ROOT / "scripts"))
import ac  # noqa: E402


class Base(unittest.TestCase):
    use_git = False

    def setUp(self):
        self.root = standalone_copy(self)
        if self.use_git:
            self.git("init", "-q")
            self.commit("base")

    def git(self, *args):
        return subprocess.run(GIT + ["-C", str(self.root)] + list(args), check=True,
                              capture_output=True, text=True).stdout.strip()

    def commit(self, message):
        self.git("add", "-A")
        self.git("commit", "-qm", message)
        return self.git("rev-parse", "HEAD")

    def run_ac(self, actor, *args):
        out = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
            code = ac.main(["--workspace", str(self.root)] + list(args[:1]) + ["--as", actor] + list(args[1:]))
        return code, out.getvalue()

    def ok(self, actor, *args):
        code, text = self.run_ac(actor, *args)
        self.assertEqual(code, 0, text)
        return text

    def refused(self, actor, *args):
        code, text = self.run_ac(actor, *args)
        self.assertEqual(code, 1, text)
        self.assertIn("Refused", text)
        return text

    def roster(self, change):
        path = self.root / "agents/roster.json"
        members = json.loads(path.read_text())
        change({m["id"]: m for m in members})
        path.write_text(json.dumps(members, ensure_ascii=False, indent=1))

    def dispatch(self, *jobs, mode="Sequence"):
        args = ["dispatch", "--request", "Fictional request", "--source", "v1",
                "--constraints", "Draft only", "--mode", mode]
        for agent, task in jobs or (("dots", "Draft"), ("muse", "Review")):
            args += ["--job", agent, task]
        return self.ok("duet", *args)

    def deliver(self, actor, job, output="Result"):
        return self.ok(actor, "deliver", "--job", job, "--output", output,
                       "--rationale", "Brief", "--open-questions", "None")

    def report_file(self, rid="R001", **fields):
        data = dict(dict(schema_version=1, reply_id=rid, lead="duet", report="Fictional report"), **fields)
        path = self.root / "reports" / (rid + ".json")
        path.write_text(json.dumps(data))
        return path


class CloseAuthorisation(Base):
    """GH-01: report and a hand-written report pass or fail together, judged by the trusted roster."""
    use_git = True

    def test_both_paths_need_the_same_grants(self):
        self.dispatch()
        self.deliver("dots", "R001-1")
        self.deliver("muse", "R001-2")
        self.commit("[dots][muse] deliveries")
        self.roster(lambda m: m["duet"].update(can_read=["requests/*.json", "reports/*.json"]))
        missing = self.commit("owner removes duet's output read grant")

        self.assertIn("no read grant for outputs/dots/R001-1.json",
                      self.refused("duet", "report", "--request", "R001", "--summary", "x"))
        self.assertFalse((self.root / "reports/R001.json").exists())
        self.report_file()
        text = self.refused("duet", "verify-change", "--base", missing)
        self.assertIn("reports/R001.json", text)
        self.assertIn("outputs/dots/R001-1.json", text)
        self.refused("dots", "verify-change", "--base", missing)
        (self.root / "reports/R001.json").unlink()

        self.roster(lambda m: m["duet"].update(can_read=["requests/*.json", "outputs/*/*.json", "reports/*.json"]))
        restored = self.commit("owner restores the grant")
        self.report_file()
        self.ok("duet", "verify-change", "--base", restored)
        self.report_file(lead="muse")
        self.assertIn("not written by duet", self.refused("duet", "verify-change", "--base", restored))
        self.report_file(reply_id="R009")
        self.refused("duet", "verify-change", "--base", restored)
        (self.root / "reports/R001.json").unlink()
        self.assertIn("R001 Done", self.ok("duet", "report", "--request", "R001", "--summary", "Fictional"))
        self.ok("duet", "verify-change", "--base", restored)


class DamagedReports(Base):
    """GH-02: a missing report means collect, a damaged one means stop and repair without rework."""

    def test_missing_versus_damaged(self):
        self.dispatch()
        self.deliver("dots", "R001-1")
        self.deliver("muse", "R001-2")
        self.assertIn("Collect: R001 is Returned", self.ok("duet", "checkin"))
        damaged = {
            "{}": "missing reply_id and report",
            "not json": "not readable",
            '{"reply_id": "R001", "report": ""}': "missing report",
            '{"reply_id": "R002", "report": "x"}': "does not match",
            '["R001"]': "not a JSON object",
            "null": "JSON null",
            "": "not readable",
        }
        path = self.root / "reports/R001.json"
        for content, reason in damaged.items():
            with self.subTest(content):
                path.write_text(content)
                before = snapshot(self.root)
                checkin = self.ok("duet", "checkin")
                self.assertIn("Repair: reports/R001.json is damaged", checkin)
                self.assertIn(reason, checkin)
                self.assertIn("do not redo", checkin)
                self.assertNotIn("Collect", checkin)
                self.assertIn("damaged report", self.refused("duet", "report", "--request", "R001", "--summary", "x"))
                self.refused("duet", "summary", "--request", "R001")
                self.assertIn("R001  Invalid", self.ok("duet", "status"))
                with self.assertRaisesRegex(ValueError, "reports/R001.json is damaged"):
                    check(self.root)
                self.assertIn("Idle", self.ok("dots", "checkin"))
                self.assertEqual(before, snapshot(self.root))
        path.unlink()
        self.assertIn("Collect: R001 is Returned", self.ok("duet", "checkin"))
        self.assertIn("R001 Done", self.ok("duet", "report", "--request", "R001", "--summary", "Fictional"))
        check(self.root)


    def test_null_delivery_is_not_a_missing_one(self):
        """Independent review of 559fdd4: JSON null must never read as 'not delivered yet'."""
        self.dispatch()
        folder = self.root / "outputs/dots"
        folder.mkdir(parents=True)
        for content in ("null", "{}", "[]", "not json"):
            with self.subTest(content):
                (folder / "R001-1.json").write_text(content)
                before = snapshot(self.root)
                checkin = self.ok("dots", "checkin")
                self.assertNotIn("Ready: R001-1", checkin)
                self.assertIn("Repair: outputs/dots/R001-1.json", checkin)
                self.assertIn("R001-1  Invalid", self.ok("duet", "status"))
                self.refused("dots", "deliver", "--job", "R001-1", "--output", "o", "--rationale", "r",
                             "--open-questions", "None")
                with self.assertRaises(ValueError):
                    check(self.root)
                self.assertEqual(before, snapshot(self.root))
        (folder / "R001-1.json").unlink()
        self.assertIn("Ready: R001-1", self.ok("dots", "checkin"))


if __name__ == "__main__":
    unittest.main()
