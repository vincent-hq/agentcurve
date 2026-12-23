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

    def dispatch(self, mode="Sequence", jobs=(("dots", "Plan"), ("muse", "Write"))):
        args = ["dispatch", "--request", "Fictional request", "--source", "v1",
                "--constraints", "Draft only", "--mode", mode]
        for agent, task in jobs:
            args += ["--job", agent, task]
        return self.ac("duet", *args)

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
        self.assertIn("Dispatched R001", run(*tool, "dispatch", "--as", "duet", "--plan", "examples/team/plan.json"))
        self.assertIn("Idle", run(*tool, "checkin", "--as", "muse"))
        self.assertIn("Ready: R001-1", run(*tool, "checkin", "--as", "dots"))
        self.assertIn("Constraints: Fictional event", run(*tool, "read", "--as", "dots", "--job", "R001-1"))
        run(*tool, "deliver", "--as", "dots", "--job", "R001-1", "--output", "Page: Noon Pages",
            "--rationale", "Short and friendly", "--open-questions", "Date undecided")
        self.assertIn("as reviewer", run(*tool, "read", "--as", "muse", "--job", "R001-2"))
        self.assertIn("Page: Noon Pages", run(*tool, "read", "--as", "muse", "--job", "R001-2"))
        run(*tool, "deliver", "--as", "muse", "--job", "R001-2", "--output", "Keep Noon Pages, shorten intro",
            "--rationale", "Checked against request", "--open-questions", "None")
        self.assertIn("shorten intro", run(*tool, "read", "--as", "dots", "--job", "R001-3"))
        run(*tool, "deliver", "--as", "dots", "--job", "R001-3", "--output", "Final Noon Pages draft",
            "--rationale", "Applied review", "--open-questions", "Date undecided")
        self.assertIn("Collect: R001 is Returned", run(*tool, "checkin", "--as", "duet"))
        self.assertIn("Final Noon Pages draft", run(*tool, "collect", "--as", "duet", "--request", "R001"))
        self.assertIn("R001 Done", run(*tool, "report", "--as", "duet", "--request", "R001",
                                       "--summary", "Site draft and review ready"))
        self.assertIn("R001  Done", run(*tool, "status", "--as", "owner"))
        run("scripts/check.py")
        run("scripts/check.py", "--public", code=1)

    def test_early_duplicate_and_cross_member_delivery(self):
        self.dispatch()
        self.deliver("muse", "R001-2", ok=False)
        self.deliver("muse", "R001-1", ok=False)
        self.ac("muse", "read", "--job", "R001-1", ok=False)
        self.ac("muse", "read", "--job", "R001-2", ok=False)
        self.deliver("dots", "R001-1")
        before = snapshot(self.root)
        self.deliver("dots", "R001-1", ok=False, output="Overwrite attempt")
        self.assertEqual(before, snapshot(self.root))
        check(self.root)

    def test_repeat_check_in_changes_nothing(self):
        self.dispatch()
        self.deliver("dots", "R001-1")
        before = snapshot(self.root)
        for member in ("duet", "dots", "muse"):
            self.assertEqual(len({self.ac(member, "checkin") for _ in range(3)}), 1)
        self.assertIn("Ready: R001-2", self.ac("muse", "checkin"))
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
            threads = [threading.Thread(target=worker, args=a) for a in (("dots", "R001-1"), ("muse", "R001-2"))]
            for t in threads:
                t.start()
            for t in threads:
                t.join()
        self.assertFalse(errors)
        for actor, job in (("dots", "R001-1"), ("muse", "R001-2")):
            data = json.loads((self.root / "outputs" / actor / (job + ".json")).read_text())
            self.assertEqual(data["output"], actor + " result")
        self.assertIn("R001  Returned", self.ac("duet", "status"))

    def test_blocked_request_stops(self):
        self.dispatch()
        self.ac("duet", "report", "--request", "R001", "--summary", "Too early", ok=False)
        self.ac("dots", "block", "--job", "R001-1", "--reason", "Source missing")
        self.assertIn("Collect: R001 is Blocked", self.ac("duet", "checkin"))
        self.assertIn("R001 Stopped", self.ac("duet", "report", "--request", "R001", "--summary", "Stopped"))
        self.ac("duet", "report", "--request", "R001", "--summary", "Again", ok=False)

    def test_revision_references_old_request(self):
        self.dispatch(jobs=(("muse", "Write"),))
        self.ac("duet", "dispatch", "--request", "Revise", "--source", "R001 v1", "--constraints", "None",
                "--revises", "R001", "--job", "muse", "Change the day")
        self.assertIn("Revises: R001", self.ac("muse", "read", "--job", "R002-1"))
        self.ac("duet", "dispatch", "--request", "x", "--source", "x", "--constraints", "x",
                "--revises", "R009", "--job", "muse", "x", ok=False)

    def test_only_members_dispatch_and_only_to_registered_members(self):
        for actor in ("nobody", "owner"):
            self.ac(actor, "dispatch", "--request", "x", "--source", "x", "--constraints", "x",
                    "--job", "muse", "x", ok=False)
        for agent in ("nobody", "owner"):
            self.ac("duet", "dispatch", "--request", "x", "--source", "x", "--constraints", "x",
                    "--job", agent, "x", ok=False)
        self.ac("duet", "dispatch", "--request", "x", "--source", "", "--constraints", "x",
                "--job", "muse", "x", ok=False)
        self.assertFalse(list((self.root / "requests").glob("R*.json")))

    def test_lead_can_work_assigned_jobs(self):
        self.dispatch(jobs=(("dots", "Find leads"), ("duet", "Verify and draft"), ("muse", "Review")))
        self.deliver("dots", "R001-1", output="Lead list")
        self.assertIn("Ready: R001-2", self.ac("duet", "checkin"))
        self.assertIn("Upstream R001-1 by dots", self.ac("duet", "read", "--job", "R001-2"))
        self.deliver("duet", "R001-2", output="Verified drafts")
        self.deliver("muse", "R001-3", output="Approved copy")
        self.assertIn("Collect: R001 is Returned", self.ac("duet", "checkin"))
        self.ac("duet", "report", "--request", "R001", "--summary", "All three steps done")
        self.assertIn("R001  Done", self.ac("duet", "status", "--request", "R001"))

    def test_read_only_members(self):
        shutil.copy(self.root / "examples/team/roster.json", self.root / "agents/roster.json")
        self.ac("duet", "dispatch", "--request", "x", "--source", "x", "--constraints", "x",
                "--job", "auditor", "x", ok=False)
        self.assertIn("Idle", self.ac("auditor", "checkin"))
        self.dispatch(jobs=(("dots", "Plan"),))
        self.ac("auditor", "status", "--request", "R001", ok=False)
        self.ac("auditor", "summary", "--request", "R001", ok=False)
        self.assertIn("No requests", self.ac("auditor", "status"))
        self.deliver("dots", "R001-1")
        self.ac("duet", "report", "--request", "R001", "--summary", "Fictional summary")
        # Codex review: an observer must be able to read the reports it is granted, and nothing else.
        self.assertIn("Report: R001", self.ac("auditor", "checkin"))
        self.assertIn("Fictional summary", self.ac("auditor", "summary", "--request", "R001"))
        self.assertIn("R001  Done", self.ac("auditor", "status"))
        self.assertNotIn("R001-1", self.ac("auditor", "status"))
        self.ac("auditor", "read", "--job", "R001-1", ok=False)
        self.ac("auditor", "collect", "--request", "R001", ok=False)
        self.ac("auditor", "deliver", "--job", "R001-1", "--output", "x", "--rationale", "x",
                "--open-questions", "x", ok=False)
        self.ac("auditor", "dispatch", "--request", "x", "--source", "x", "--constraints", "x",
                "--job", "dots", "x", ok=False)
        members = json.loads((self.root / "agents/roster.json").read_text())
        members[2]["can_write"] = []
        self.roster(members)
        self.ac("duet", "dispatch", "--request", "x", "--source", "x", "--constraints", "x",
                "--job", "muse", "x", ok=False)

    def test_observer_cannot_hold_write_grants(self):
        members = json.loads((self.root / "examples/team/roster.json").read_text())
        for grant in ("tasks/*/r*/03-notes.md", "outputs/auditor/*.json", "reports/*.json"):
            with self.subTest(grant):
                members[3]["can_write"] = [grant]
                self.roster(members)
                with self.assertRaises(ValueError):
                    check(self.root)
        members[3]["can_write"] = []
        members[0]["can_write"].append("tasks/*/r*/09-lead.md")
        self.roster(members)
        with self.assertRaises(ValueError):
            check(self.root)

    def test_missing_upstream_grant_blocks_dispatch_delivery_and_close(self):
        """Codex review: a worker that cannot read the earlier step must not deliver or let the lead close."""
        members = json.loads((self.root / "agents/roster.json").read_text())
        members[2]["can_read"] = ["requests/*.json"]
        self.roster(members)
        text = self.ac("duet", "dispatch", "--request", "x", "--source", "x", "--constraints", "x",
                       "--job", "dots", "Plan", "--job", "muse", "Write", ok=False)
        self.assertIn("could never finish", text)
        self.assertFalse(list((self.root / "requests").glob("R*.json")))
        # Parallel jobs need no upstream, so the same roster may dispatch them.
        self.dispatch("Parallel")
        # Grants removed after dispatch are caught again at delivery.
        members[2]["can_read"] = ["requests/*.json", "outputs/*/*.json"]
        self.roster(members)
        self.dispatch()
        self.deliver("dots", "R002-1")
        members[2]["can_read"] = ["requests/*.json"]
        self.roster(members)
        self.ac("muse", "read", "--job", "R002-2", ok=False)
        self.deliver("muse", "R002-2", ok=False)
        self.ac("muse", "block", "--job", "R002-2", "--reason", "x", ok=False)
        self.assertFalse((self.root / "outputs/muse/R002-2.json").exists())
        self.ac("duet", "report", "--request", "R002", "--summary", "x", ok=False)
        members[0]["can_read"] = ["requests/*.json", "reports/*.json"]
        self.roster(members)
        self.ac("duet", "dispatch", "--request", "x", "--source", "x", "--constraints", "x",
                "--job", "dots", "Plan", ok=False)

    def test_invalid_request_refuses_work(self):
        """Codex review: a Ready job inside an Invalid request must not be read or delivered."""
        self.dispatch()
        early = dict(reply_id="R001-2", agent="muse", status="Submitted", output="o", rationale="r",
                     open_questions="None")
        folder = self.root / "outputs/muse"
        folder.mkdir(parents=True)
        (folder / "R001-2.json").write_text(json.dumps(early))
        self.assertIn("R001  Invalid", self.ac("duet", "status"))
        self.assertIn("Idle", self.ac("dots", "checkin"))
        self.ac("dots", "read", "--job", "R001-1", ok=False)
        self.deliver("dots", "R001-1", ok=False)
        self.ac("dots", "block", "--job", "R001-1", "--reason", "x", ok=False)
        self.assertFalse((self.root / "outputs/dots/R001-1.json").exists())
        self.ac("duet", "report", "--request", "R001", "--summary", "x", ok=False)

    def test_unauthorized_read(self):
        members = json.loads((self.root / "agents/roster.json").read_text())
        self.dispatch()
        self.deliver("dots", "R001-1")
        members[2]["can_read"] = ["requests/*.json"]
        self.roster(members)
        self.ac("muse", "read", "--job", "R001-2", ok=False)
        members[2]["can_read"] = ["outputs/*/*.json"]
        self.roster(members)
        self.ac("muse", "read", "--job", "R001-2", ok=False)
        self.ac("muse", "status", "--request", "R001")
        self.ac("dots", "collect", "--request", "R001", ok=False)

    def test_path_escape_and_symlinks(self):
        self.dispatch()
        for job in ("../R001-1", "R001-1/../../x", "R001-9"):
            self.deliver("dots", job, ok=False)
        outside = self.root.parent / "outside"
        outside.mkdir()
        (self.root / "outputs/dots").symlink_to(outside, target_is_directory=True)
        self.deliver("dots", "R001-1", ok=False)
        self.assertEqual(list(outside.iterdir()), [])
        (self.root / "outputs/dots").unlink()
        (self.root / "outputs").rename(self.root / "outputs-real")
        (self.root / "outputs").symlink_to(outside, target_is_directory=True)
        self.deliver("dots", "R001-1", ok=False)
        self.assertEqual(list(outside.iterdir()), [])

    def test_planted_temp_link_is_not_followed(self):
        self.dispatch()
        target = self.root.parent / "victim.txt"
        target.write_text("unchanged")
        folder = self.root / "outputs/dots"
        folder.mkdir(parents=True)
        for pid in range(os.getpid() - 5, os.getpid() + 5):
            (folder / (".R001-1.json.%d.tmp" % pid)).symlink_to(target)
        self.deliver("dots", "R001-1")
        self.assertEqual(target.read_text(), "unchanged")
        self.assertFalse((folder / "R001-1.json").is_symlink())

    def test_roster_rejects_escalation(self):
        base = json.loads((self.root / "agents/roster.json").read_text())
        bad = [
            ("muse", "can_write", "outputs/dots/*.json"),
            ("muse", "can_write", "requests/dots/*.json"),
            ("muse", "can_write", "reports/*.md"),
            ("muse", "can_write", "notices/*.json"),
            ("muse", "can_write", "agents/roster.json"),
            ("duet", "can_write", "outputs/dots/*.json"),
            ("muse", "can_read", "outputs/../secret.json"),
            ("muse", "can_read", "config/owner.json"),
            ("muse", "can_write", "outputs/muse/../../x.json"),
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
        members.append(dict(index["dots"], id="lead2", duty="lead", can_write=[]))
        self.roster(members)
        with self.assertRaises(ValueError):
            check(self.root)

    def test_legacy_roster_keeps_working_without_new_rights(self):
        self.roster([{"id": "dots", "role": "企劃", "platform": "x", "can_write": ["tasks/*/r*/01-plan.md"]},
                     {"id": "muse", "role": "撰稿", "platform": "x", "can_write": ["tasks/*/r*/02-invite.md"]}])
        round_dir = self.root / "tasks/workshop/r1"
        round_dir.mkdir(parents=True)
        (round_dir / "brief.md").write_text("Fictional brief")
        (round_dir / "01-plan.md").write_text("Plan")
        check(self.root)
        self.ac("dots", "checkin", ok=False)
        self.ac("dots", "dispatch", "--request", "x", "--source", "x", "--constraints", "x",
                "--job", "muse", "x", ok=False)
        self.ac("dots", "read", "--job", "R001-1", ok=False)

    def test_invalid_data_stops_check(self):
        self.dispatch()
        orphan = self.root / "outputs/muse/R001-9.json"
        orphan.parent.mkdir(parents=True)
        orphan.write_text("{}")
        with self.assertRaises(ValueError):
            check(self.root)
        orphan.unlink()
        early = dict(reply_id="R001-2", agent="muse", status="Submitted", output="o", rationale="r",
                     open_questions="None")
        (self.root / "outputs/muse/R001-2.json").write_text(json.dumps(early))
        with self.assertRaisesRegex(ValueError, "R001 is Invalid"):
            check(self.root)
        self.ac("muse", "deliver", "--job", "R001-2", "--output", "o", "--rationale", "r",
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
        members[2]["can_write"].append("outputs/dots/*.json")
        members[2]["can_read"].append("reports/*.json")
        roster.write_text(json.dumps(members))
        code, text = self.ac("checkin", "--as", "muse")
        self.assertEqual(code, 1)
        self.assertIn("Uncommitted roster", text)
        base = self.git("rev-parse", "HEAD")
        self.commit("[writer] widen")
        code, text = self.ac("verify-change", "--as", "muse", "--base", base)
        self.assertEqual(code, 1)
        self.assertIn("agents/roster.json", text)
        code, text = self.ac("verify-change", "--as", "owner", "--base", base)
        self.assertEqual(code, 0, text)
        self.assertIn("Review every grant", text)

    def test_delivery_change_checked_against_base(self):
        self.assertEqual(self.ac("dispatch", "--as", "duet", "--plan", "examples/team/plan.json")[0], 0)
        base = self.commit("[lead] R001")
        code, text = self.ac("verify-change", "--as", "duet", "--base", base + "~1")
        self.assertEqual(code, 0, text)
        self.assertEqual(self.ac("deliver", "--as", "dots", "--job", "R001-1", "--output", "o",
                                 "--rationale", "r", "--open-questions", "None")[0], 0)
        self.assertEqual(self.ac("verify-change", "--as", "dots", "--base", base)[0], 0)
        code, text = self.ac("verify-change", "--as", "muse", "--base", base)
        self.assertEqual(code, 1)
        self.assertIn("another member", text)
        self.commit("[planner] R001-1")
        # A forged second delivery and an edit of history are both refused.
        forged = self.root / "outputs/muse/R001-3.json"
        forged.parent.mkdir()
        forged.write_text(json.dumps({"reply_id": "R001-3", "status": "Submitted", "output": "o",
                                      "rationale": "r", "open_questions": "None"}))
        (self.root / "requests/R001.json").write_text("{}")
        code, text = self.ac("verify-change", "--as", "muse", "--base", "HEAD")
        self.assertEqual(code, 1)
        self.assertIn("M requests/R001.json", text)
        self.assertIn("R001-3", text)


if __name__ == "__main__":
    unittest.main()
