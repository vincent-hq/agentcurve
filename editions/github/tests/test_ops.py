"""Offline end-to-end and permission tests for scripts/ac.py on standalone copies."""
import contextlib
import hashlib
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import threading
import unittest
from pathlib import Path

from scripts.check import ROOT, check

sys.path.insert(0, str(ROOT / "scripts"))
import ac  # noqa: E402

IGNORE = shutil.ignore_patterns(".trial", "__pycache__", "*.pyc", ".git", ".venv", ".DS_Store")
GIT = ["git", "-c", "user.name=Fixture", "-c", "user.email=fixture@example.invalid",
       "-c", "commit.gpgsign=false", "-c", "init.defaultBranch=main"]


def standalone_copy(test):
    temp = tempfile.TemporaryDirectory()
    test.addCleanup(temp.cleanup)
    root = Path(temp.name) / "team"
    shutil.copytree(ROOT, root, ignore=IGNORE)
    return root


def snapshot(root):
    return {p.relative_to(root).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in sorted(root.rglob("*")) if p.is_file() and ".git" not in p.parts}


class Ops(unittest.TestCase):
    def setUp(self):
        self.root = standalone_copy(self)

    def ac(self, actor, *args, ok=True):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = ac.main(["--workspace", str(self.root)] + list(args[:1]) + ["--as", actor] + list(args[1:]))
        if ok:
            self.assertEqual(code, 0, err.getvalue())
        else:
            self.assertEqual(code, 1, out.getvalue())
            self.assertIn("Refused", err.getvalue())
        return out.getvalue() + err.getvalue()

    def roster(self, members):
        (self.root / "agents/roster.json").write_text(json.dumps(members), encoding="utf-8")

    def dispatch(self, mode="Sequence", jobs=(("planner", "Plan"), ("writer", "Write"))):
        args = ["dispatch", "--request", "Fictional request", "--source", "v1",
                "--constraints", "Draft only", "--mode", mode]
        for agent, task in jobs:
            args += ["--job", agent, task]
        return self.ac("lead", *args)

    def deliver(self, actor, job, ok=True, output="Result"):
        return self.ac(actor, "deliver", "--job", job, "--output", output,
                       "--rationale", "Brief", "--open-questions", "None", ok=ok)

    def test_standalone_end_to_end(self):
        """Run the documented commands with a separate interpreter in an independent copy."""
        def run(*args, code=0):
            result = subprocess.run([sys.executable, "-B"] + list(args), cwd=self.root,
                                    capture_output=True, text=True)
            self.assertEqual(result.returncode, code, result.stdout + result.stderr)
            return result.stdout

        run("scripts/check.py", "--public")
        tool = ["scripts/ac.py", "--workspace", "."]
        self.assertIn("Dispatched R001", run(*tool, "dispatch", "--as", "lead", "--plan", "examples/team/plan.json"))
        self.assertIn("Idle", run(*tool, "checkin", "--as", "writer"))
        self.assertIn("Ready: R001-1", run(*tool, "checkin", "--as", "planner"))
        self.assertIn("Constraints: 30 minutes", run(*tool, "read", "--as", "planner", "--job", "R001-1"))
        run(*tool, "deliver", "--as", "planner", "--job", "R001-1", "--output", "Agenda: Reply Clinic",
            "--rationale", "Three parts", "--open-questions", "None")
        upstream = run(*tool, "read", "--as", "writer", "--job", "R001-2")
        self.assertIn("Agenda: Reply Clinic", upstream)
        run(*tool, "deliver", "--as", "writer", "--job", "R001-2", "--output", "Join Reply Clinic",
            "--rationale", "Used agenda", "--open-questions", "Date undecided")
        self.assertIn("as reviewer", run(*tool, "read", "--as", "planner", "--job", "R001-3"))
        run(*tool, "deliver", "--as", "planner", "--job", "R001-3", "--output", "Timing matches",
            "--rationale", "Compared", "--open-questions", "None")
        self.assertIn("Collect: R001 is Returned", run(*tool, "checkin", "--as", "lead"))
        self.assertIn("Join Reply Clinic", run(*tool, "collect", "--as", "lead", "--request", "R001"))
        self.assertIn("R001 Done", run(*tool, "report", "--as", "lead", "--request", "R001",
                                       "--summary", "Agenda and invitation ready"))
        self.assertIn("R001  Done", run(*tool, "status", "--as", "owner"))
        run("scripts/check.py")
        run("scripts/check.py", "--public", code=1)

    def test_early_duplicate_and_cross_member_delivery(self):
        self.dispatch()
        self.deliver("writer", "R001-2", ok=False)
        self.deliver("writer", "R001-1", ok=False)
        self.ac("writer", "read", "--job", "R001-1", ok=False)
        self.ac("writer", "read", "--job", "R001-2", ok=False)
        self.deliver("planner", "R001-1")
        before = snapshot(self.root)
        self.deliver("planner", "R001-1", ok=False, output="Overwrite attempt")
        self.assertEqual(before, snapshot(self.root))
        check(self.root)

    def test_repeat_check_in_changes_nothing(self):
        self.dispatch()
        self.deliver("planner", "R001-1")
        before = snapshot(self.root)
        for member in ("lead", "planner", "writer"):
            self.assertEqual(len({self.ac(member, "checkin") for _ in range(3)}), 1)
        self.assertIn("Ready: R001-2", self.ac("writer", "checkin"))
        self.assertEqual(before, snapshot(self.root))

    def test_parallel_deliveries_do_not_overwrite(self):
        self.dispatch("Parallel")
        errors = []

        def worker(actor, job):
            try:
                self.assertEqual(ac.main(["--workspace", str(self.root), "deliver", "--as", actor,
                                          "--job", job, "--output", actor + " result",
                                          "--rationale", "r", "--open-questions", "None"]), 0)
            except AssertionError as error:
                errors.append(error)

        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            threads = [threading.Thread(target=worker, args=a) for a in (("planner", "R001-1"), ("writer", "R001-2"))]
            for t in threads:
                t.start()
            for t in threads:
                t.join()
        self.assertFalse(errors)
        for actor, job in (("planner", "R001-1"), ("writer", "R001-2")):
            data = json.loads((self.root / "outputs" / actor / (job + ".json")).read_text())
            self.assertEqual(data["output"], actor + " result")
        self.assertIn("R001  Returned", self.ac("lead", "status"))

    def test_blocked_request_stops(self):
        self.dispatch()
        self.ac("lead", "report", "--request", "R001", "--summary", "Too early", ok=False)
        self.ac("planner", "block", "--job", "R001-1", "--reason", "Source missing")
        self.assertIn("Collect: R001 is Blocked", self.ac("lead", "checkin"))
        self.assertIn("R001 Stopped", self.ac("lead", "report", "--request", "R001", "--summary", "Stopped"))
        self.ac("lead", "report", "--request", "R001", "--summary", "Again", ok=False)

    def test_revision_references_old_request(self):
        self.dispatch(jobs=(("writer", "Write"),))
        self.ac("lead", "dispatch", "--request", "Revise", "--source", "R001 v1", "--constraints", "None",
                "--revises", "R001", "--job", "writer", "Change the day")
        self.assertIn("Revises: R001", self.ac("writer", "read", "--job", "R002-1"))
        self.ac("lead", "dispatch", "--request", "x", "--source", "x", "--constraints", "x",
                "--revises", "R009", "--job", "writer", "x", ok=False)

    def test_only_lead_dispatches_registered_workers(self):
        self.ac("planner", "dispatch", "--request", "x", "--source", "x", "--constraints", "x",
                "--job", "writer", "x", ok=False)
        for agent in ("lead", "nobody", "owner"):
            self.ac("lead", "dispatch", "--request", "x", "--source", "x", "--constraints", "x",
                    "--job", agent, "x", ok=False)
        self.ac("lead", "dispatch", "--request", "x", "--source", "", "--constraints", "x",
                "--job", "writer", "x", ok=False)
        self.assertFalse(list((self.root / "requests").glob("R*.json")))

    def test_read_only_members(self):
        shutil.copy(self.root / "examples/team/roster.json", self.root / "agents/roster.json")
        self.ac("lead", "dispatch", "--request", "x", "--source", "x", "--constraints", "x",
                "--job", "auditor", "x", ok=False)
        self.ac("auditor", "checkin", ok=False)
        members = json.loads((self.root / "agents/roster.json").read_text())
        members[2]["can_write"] = []
        self.roster(members)
        self.ac("lead", "dispatch", "--request", "x", "--source", "x", "--constraints", "x",
                "--job", "writer", "x", ok=False)
        self.dispatch(jobs=(("planner", "Plan"),))
        self.ac("auditor", "status", "--request", "R001", ok=False)
        self.assertIn("No requests", self.ac("auditor", "status"))

    def test_unauthorized_read(self):
        members = json.loads((self.root / "agents/roster.json").read_text())
        self.dispatch()
        self.deliver("planner", "R001-1")
        members[2]["can_read"] = ["requests/*.json"]
        self.roster(members)
        self.ac("writer", "read", "--job", "R001-2", ok=False)
        members[2]["can_read"] = ["outputs/*/*.json"]
        self.roster(members)
        self.ac("writer", "read", "--job", "R001-2", ok=False)
        self.ac("writer", "status", "--request", "R001")
        self.ac("planner", "collect", "--request", "R001", ok=False)

    def test_path_escape_and_symlinks(self):
        self.dispatch()
        for job in ("../R001-1", "R001-1/../../x", "R001-9"):
            self.deliver("planner", job, ok=False)
        outside = self.root.parent / "outside"
        outside.mkdir()
        (self.root / "outputs/planner").symlink_to(outside, target_is_directory=True)
        self.deliver("planner", "R001-1", ok=False)
        self.assertEqual(list(outside.iterdir()), [])
        (self.root / "outputs/planner").unlink()
        (self.root / "outputs").rename(self.root / "outputs-real")
        (self.root / "outputs").symlink_to(outside, target_is_directory=True)
        self.deliver("planner", "R001-1", ok=False)
        self.assertEqual(list(outside.iterdir()), [])

    def test_planted_temp_link_is_not_followed(self):
        self.dispatch()
        target = self.root.parent / "victim.txt"
        target.write_text("unchanged")
        folder = self.root / "outputs/planner"
        folder.mkdir(parents=True)
        for pid in range(os.getpid() - 5, os.getpid() + 5):
            (folder / (".R001-1.json.%d.tmp" % pid)).symlink_to(target)
        self.deliver("planner", "R001-1")
        self.assertEqual(target.read_text(), "unchanged")
        self.assertFalse((folder / "R001-1.json").is_symlink())

    def test_roster_rejects_escalation(self):
        base = json.loads((self.root / "agents/roster.json").read_text())
        bad = [
            ("writer", "can_write", "outputs/planner/*.json"),
            ("writer", "can_write", "requests/*.json"),
            ("writer", "can_write", "agents/roster.json"),
            ("lead", "can_write", "outputs/lead/*.json"),
            ("writer", "can_read", "outputs/../secret.json"),
            ("writer", "can_read", "config/owner.json"),
            ("writer", "can_write", "outputs/writer/../../x.json"),
        ]
        index = {m["id"]: m for m in base}
        for actor, key, grant in bad:
            with self.subTest(grant):
                members = json.loads(json.dumps(base))
                next(m for m in members if m["id"] == actor)[key].append(grant)
                self.roster(members)
                with self.assertRaises(ValueError):
                    check(self.root)
        members = json.loads(json.dumps(base))
        members.append(dict(index["planner"], id="lead2", duty="lead", can_write=[]))
        self.roster(members)
        with self.assertRaises(ValueError):
            check(self.root)

    def test_legacy_roster_keeps_working_without_new_rights(self):
        self.roster([{"id": "planner", "role": "企劃", "platform": "x", "can_write": ["tasks/*/r*/01-plan.md"]},
                     {"id": "writer", "role": "撰稿", "platform": "x", "can_write": ["tasks/*/r*/02-invite.md"]}])
        round_dir = self.root / "tasks/workshop/r1"
        round_dir.mkdir(parents=True)
        (round_dir / "brief.md").write_text("Fictional brief")
        (round_dir / "01-plan.md").write_text("Plan")
        check(self.root)
        self.ac("planner", "checkin", ok=False)
        self.ac("planner", "dispatch", "--request", "x", "--source", "x", "--constraints", "x",
                "--job", "writer", "x", ok=False)
        self.ac("planner", "read", "--job", "R001-1", ok=False)

    def test_invalid_data_stops_check(self):
        self.dispatch()
        orphan = self.root / "outputs/writer/R001-9.json"
        orphan.parent.mkdir(parents=True)
        orphan.write_text("{}")
        with self.assertRaises(ValueError):
            check(self.root)
        orphan.unlink()
        early = dict(reply_id="R001-2", agent="writer", status="Submitted", output="o", rationale="r",
                     open_questions="None")
        (self.root / "outputs/writer/R001-2.json").write_text(json.dumps(early))
        with self.assertRaisesRegex(ValueError, "R001 is Invalid"):
            check(self.root)
        self.ac("writer", "deliver", "--job", "R001-2", "--output", "o", "--rationale", "r",
                "--open-questions", "None", ok=False)


class GitChecks(unittest.TestCase):
    """Authorise changes with the roster at a trusted base, never the roster in the change."""

    def setUp(self):
        self.root = standalone_copy(self)
        self.git("init", "-q")
        self.git("add", "-A")
        self.git("commit", "-qm", "base")

    def git(self, *args):
        return subprocess.run(GIT + ["-C", str(self.root)] + list(args), check=True,
                              capture_output=True, text=True).stdout.strip()

    def ac(self, *args):
        out = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
            code = ac.main(["--workspace", str(self.root)] + list(args))
        return code, out.getvalue()

    def commit(self, message):
        self.git("add", "-A")
        self.git("commit", "-qm", message)
        return self.git("rev-parse", "HEAD")

    def test_self_escalation_is_refused(self):
        roster = self.root / "agents/roster.json"
        members = json.loads(roster.read_text())
        members[2]["can_write"].append("outputs/planner/*.json")
        members[2]["can_read"].append("reports/*.json")
        roster.write_text(json.dumps(members))
        code, text = self.ac("checkin", "--as", "writer")
        self.assertEqual(code, 1)
        self.assertIn("Uncommitted roster", text)
        base = self.git("rev-parse", "HEAD")
        self.commit("[writer] widen")
        code, text = self.ac("verify-change", "--as", "writer", "--base", base)
        self.assertEqual(code, 1)
        self.assertIn("agents/roster.json", text)
        code, text = self.ac("verify-change", "--as", "owner", "--base", base)
        self.assertEqual(code, 0, text)
        self.assertIn("Review every grant", text)

    def test_delivery_change_checked_against_base(self):
        self.assertEqual(self.ac("dispatch", "--as", "lead", "--plan", "examples/team/plan.json")[0], 0)
        base = self.commit("[lead] R001")
        code, text = self.ac("verify-change", "--as", "lead", "--base", base + "~1")
        self.assertEqual(code, 0, text)
        self.assertEqual(self.ac("deliver", "--as", "planner", "--job", "R001-1", "--output", "o",
                                 "--rationale", "r", "--open-questions", "None")[0], 0)
        self.assertEqual(self.ac("verify-change", "--as", "planner", "--base", base)[0], 0)
        code, text = self.ac("verify-change", "--as", "writer", "--base", base)
        self.assertEqual(code, 1)
        self.assertIn("another member", text)
        self.commit("[planner] R001-1")
        # A forged second delivery and an edit of history are both refused.
        forged = self.root / "outputs/writer/R001-3.json"
        forged.parent.mkdir()
        forged.write_text(json.dumps({"reply_id": "R001-3", "status": "Submitted", "output": "o",
                                      "rationale": "r", "open_questions": "None"}))
        (self.root / "requests/R001.json").write_text("{}")
        code, text = self.ac("verify-change", "--as", "writer", "--base", "HEAD")
        self.assertEqual(code, 1)
        self.assertIn("M requests/R001.json", text)
        self.assertIn("R001-3", text)


if __name__ == "__main__":
    unittest.main()
