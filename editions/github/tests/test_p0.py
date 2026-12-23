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


class Recovery(Base):
    """AC-01: only a written but wrong delivery is corrected, by its own member, within the limit."""
    use_git = True

    def five_steps(self):
        self.dispatch(("dots", "1"), ("muse", "2"), ("dots", "3"), ("muse", "4"), ("dots", "5"))
        for actor, job in (("dots", "R001-1"), ("muse", "R001-2"), ("dots", "R001-3")):
            self.deliver(actor, job)

    def write(self, rel, data):
        path = self.root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(data))
        return path

    def correct(self, actor, job, reason="Fix missing fields", **extra):
        args = ["correct", "--job", job, "--reason", reason, "--output", "Fixed", "--rationale", "Checked",
                "--open-questions", "None"]
        for key, value in extra.items():
            args += ["--" + key.replace("_", "-"), value]
        return self.run_ac(actor, *args)

    def test_fourth_of_five_fails_then_only_fifth_is_released(self):
        self.five_steps()
        base = self.commit("[team] three steps")
        done = {k: v for k, v in snapshot(self.root).items() if k.startswith("outputs/")}
        self.write("outputs/muse/R001-4.json", dict(reply_id="R001-4", agent="muse", status="Submitted",
                                                     open_questions="x"))
        self.assertIn("R001-4  Invalid", self.ok("duet", "status"))
        self.assertIn("R001-5  Waiting", self.ok("duet", "status"))
        self.assertNotIn("Ready: R001-5", self.ok("dots", "checkin"))
        self.assertIn("Repair: outputs/muse/R001-4.json", self.ok("muse", "checkin"))
        diagnosis = self.ok("muse", "recover", "--job", "R001-4")
        self.assertIn("Wrong delivery (missing output, rationale)", diagnosis)
        self.assertIn("attempt 2 of 3", diagnosis)
        self.assertIn("Run recover", self.refused("muse", "deliver", "--job", "R001-4", "--output", "o",
                                                  "--rationale", "r", "--open-questions", "None"))
        self.assertIn("assigned to muse", self.refused("dots", "recover", "--job", "R001-4")
                      .replace("cannot diagnose", "assigned to muse"))
        code, text = self.correct("dots", "R001-4")
        self.assertEqual(code, 1, text)
        code, text = self.correct("muse", "R001-4", reason=" ")
        self.assertEqual(code, 1, text)
        self.commit("[muse] wrong delivery")

        code, text = self.correct("muse", "R001-4")
        self.assertEqual(code, 0, text)
        self.assertIn("R001-4 Returned after attempt 2. Request R001 is Active.", text)
        record = json.loads((self.root / "outputs/muse/R001-4.a2.json").read_text())
        self.assertEqual((record["corrects"], record["operator"], record["attempt"], record["reason"]),
                         ("R001-4", "muse", 2, "Fix missing fields"))
        self.assertEqual(record["previous"], "outputs/muse/R001-4.json")
        self.assertIn("missing", (self.root / "outputs/muse/R001-4.json").read_text() + "missing")
        after = {k: v for k, v in snapshot(self.root).items() if k in done}
        self.assertEqual(done, after)
        self.assertIn("Ready: R001-5", self.ok("dots", "checkin"))
        status = self.ok("duet", "status")
        for job, state in (("R001-1", "Returned"), ("R001-4", "Returned"), ("R001-5", "Ready")):
            self.assertIn("%s  %s" % (job, state), status)
        code, text = self.correct("muse", "R001-4")
        self.assertIn("final", text)
        self.ok("muse", "verify-change", "--base", "HEAD")
        self.refused("dots", "verify-change", "--base", "HEAD")
        check(self.root)
        self.ok("muse", "verify-change", "--base", base)

    def test_wrong_reply_id_then_limit(self):
        self.dispatch(("dots", "1"), ("muse", "2"))
        self.write("outputs/dots/R001-1.json", dict(reply_id="R009-1", agent="dots", status="Submitted",
                                                     output="o", rationale="r", open_questions="None"))
        self.assertIn("reply_id R009-1 is not R001-1", self.ok("dots", "recover", "--job", "R001-1"))
        self.write("outputs/dots/R001-1.a2.json", dict(reply_id="R009-1", agent="dots", operator="dots",
                                                        attempt=2, corrects="R001-1", reason="retry",
                                                        status="Submitted", output="o", rationale="r",
                                                        open_questions="None"))
        self.assertIn("attempt 3 of 3", self.ok("dots", "recover", "--job", "R001-1"))
        self.write("outputs/dots/R001-1.a3.json", dict(reply_id="R001-1", agent="dots", operator="dots",
                                                        attempt=3, corrects="R001-1", reason="retry",
                                                        status="Submitted", open_questions="None"))
        self.assertIn("limit is reached", self.ok("dots", "recover", "--job", "R001-1"))
        code, text = self.correct("dots", "R001-1")
        self.assertIn("Attempt limit", text)
        self.assertFalse((self.root / "outputs/dots/R001-1.a4.json").exists())
        self.write("outputs/dots/R001-1.a4.json", dict(reply_id="R001-1", agent="dots", operator="dots",
                                                        attempt=4, corrects="R001-1", reason="retry",
                                                        status="Submitted", output="o", rationale="r",
                                                        open_questions="None"))
        self.assertIn("more than 3 attempts", self.ok("dots", "recover", "--job", "R001-1"))
        with self.assertRaisesRegex(ValueError, "more than 3 attempts"):
            check(self.root)

    def test_overreach_and_final_results(self):
        self.dispatch(("dots", "1"), ("muse", "2"), ("dots", "3"), mode="Parallel")
        self.write("outputs/dots/R001-1.json", dict(reply_id="R001-1", agent="dots", status="Submitted"))
        self.write("outputs/muse/R001-1.a2.json", dict(reply_id="R001-1", agent="muse", operator="muse", attempt=2,
                                                        corrects="R001-1", reason="x", status="Submitted",
                                                        output="o", rationale="r", open_questions="None"))
        with self.assertRaisesRegex(ValueError, "Delivery without a matching job: outputs/muse/R001-1.a2.json"):
            check(self.root)
        (self.root / "outputs/muse/R001-1.a2.json").unlink()
        self.write("outputs/dots/R001-1.a2.json", dict(reply_id="R001-1", agent="muse", operator="muse", attempt=2,
                                                        corrects="R001-1", reason="x", status="Submitted",
                                                        output="o", rationale="r", open_questions="None"))
        self.assertIn("is not by dots", self.ok("dots", "recover", "--job", "R001-1"))
        (self.root / "outputs/dots/R001-1.a2.json").unlink()
        self.refused("muse", "deliver", "--job", "R001-2", "--output", "o", "--rationale", "r",
                     "--open-questions", "None")  # one wrong parallel job stops the request
        self.assertEqual(self.correct("dots", "R001-1")[0], 0)
        self.deliver("muse", "R001-2")
        code, text = self.correct("muse", "R001-2")
        self.assertIn("final", text)
        self.assertIn("valid result and final", self.ok("muse", "recover", "--job", "R001-2"))
        self.ok("dots", "block", "--job", "R001-3", "--reason", "Publishing step timed out", "--external-unknown")
        self.assertIn("External result unknown", self.ok("dots", "recover", "--job", "R001-3"))
        code, text = self.correct("dots", "R001-3")
        self.assertIn("final", text)
        self.assertIn("External result unknown", json.loads(
            (self.root / "outputs/dots/R001-3.json").read_text())["open_questions"])

    def test_refused_command_needs_no_correction(self):
        self.dispatch(("dots", "1"),)
        before = snapshot(self.root)
        self.refused("dots", "deliver", "--job", "R001-1", "--output", "o", "--rationale", " ",
                     "--open-questions", "None")
        self.assertEqual(before, snapshot(self.root))
        self.assertIn("Nothing was written", self.ok("dots", "recover", "--job", "R001-1"))
        code, text = self.correct("dots", "R001-1")
        self.assertIn("Use deliver", text)


    def test_downstream_and_lead_use_the_counted_version(self):
        """Independent review: after correcting R001-4, step 5 and the lead must see the fix, never the wrong original."""
        self.five_steps()
        self.write("outputs/muse/R001-4.json", dict(reply_id="R009-4", agent="muse", status="Submitted",
                                                     output="WRONG ORIGINAL", rationale="r", open_questions="None"))
        code, text = self.correct("muse", "R001-4", reason="Wrong reply_id")
        self.assertEqual(code, 0, text)
        read = self.ok("dots", "read", "--job", "R001-5")
        self.assertIn("Fixed", read)
        self.assertIn("outputs/muse/R001-4.a2.json", read)
        self.assertNotIn("WRONG ORIGINAL", read)
        self.deliver("dots", "R001-5")
        collect = self.ok("duet", "collect", "--request", "R001")
        self.assertIn("Counted version: outputs/muse/R001-4.a2.json", collect)
        self.assertNotIn("WRONG ORIGINAL", collect)
        base = self.commit("[team] corrected and finished")

        # Grants are checked on the file actually read, not on the original name.
        narrow = ["requests/*.json", "outputs/dots/*.json", "outputs/muse/R001-2.json", "outputs/muse/R001-4.json"]
        self.roster(lambda m: m["dots"].update(can_read=narrow))
        self.roster(lambda m: m["duet"].update(can_read=["requests/*.json", "reports/*.json", "outputs/dots/*.json",
                                                         "outputs/muse/R001-2.json", "outputs/muse/R001-4.json"]))
        narrowed = self.commit("owner narrows grants to original names")
        self.assertIn("outputs/muse/R001-4.a2.json", self.refused("dots", "read", "--job", "R001-5"))
        self.assertIn("outputs/muse/R001-4.a2.json", self.refused("duet", "report", "--request", "R001",
                                                                  "--summary", "x"))
        self.report_file()
        self.assertIn("outputs/muse/R001-4.a2.json", self.refused("duet", "verify-change", "--base", narrowed))
        (self.root / "reports/R001.json").unlink()
        self.roster(lambda m: m["duet"].update(can_read=["requests/*.json", "reports/*.json", "outputs/*/*.json"]))
        self.roster(lambda m: m["dots"].update(can_read=["requests/*.json", "outputs/*/*.json"]))
        restored = self.commit("owner restores grants")
        self.ok("dots", "read", "--job", "R001-5")
        self.report_file()
        self.ok("duet", "verify-change", "--base", restored)
        (self.root / "reports/R001.json").unlink()
        self.assertIn("R001 Done", self.ok("duet", "report", "--request", "R001", "--summary", "Fixed and done"))
        self.assertTrue(base)


    def test_only_canonical_correction_names(self):
        """Independent review of ef4da68: R001-4.a02.json passed checks and crashed read."""
        self.five_steps()
        self.write("outputs/muse/R001-4.json", dict(reply_id="R009-4", agent="muse", status="Submitted",
                                                     output="WRONG ORIGINAL", rationale="r", open_questions="None"))
        base = self.commit("[muse] wrong delivery")
        self.assertEqual(self.correct("muse", "R001-4")[0], 0)
        good = self.root / "outputs/muse/R001-4.a2.json"
        for odd in ("R001-4.a02.json", "R001-4.a002.json", "R001-4.a1.json", "R001-4.a2.json.bak", "R001-4.a2.JSON"):
            with self.subTest(odd):
                good.rename(good.parent / odd)
                self.assertIn("R001-4  Invalid", self.ok("duet", "status"))
                code, text = self.run_ac("dots", "read", "--job", "R001-5")
                self.assertEqual(code, 1, text)
                self.assertNotIn("Traceback", text)
                self.assertIn("non-canonical correction file " + odd, self.ok("muse", "recover", "--job", "R001-4"))
                with self.assertRaisesRegex(ValueError, "non-canonical correction file"):
                    check(self.root)
                self.refused("muse", "verify-change", "--base", base)
                (good.parent / odd).rename(good)
        self.ok("dots", "read", "--job", "R001-5")
        self.ok("muse", "verify-change", "--base", base)

    def test_verify_change_applies_the_same_correction_rules(self):
        """Security review: verify-change checks the write grant, expiry and turn exactly like correct."""
        self.dispatch(("dots", "1"), ("muse", "2"))
        self.write("outputs/dots/R001-1.json", dict(reply_id="R001-1", agent="dots", status="Submitted"))
        base = self.commit("[dots] wrong delivery")
        self.assertEqual(self.correct("dots", "R001-1")[0], 0)
        self.ok("dots", "verify-change", "--base", base)
        self.roster(lambda m: m["dots"].update(can_write=["outputs/dots/R001-1.json"]))
        narrowed = self.commit("owner allows only the original file name")
        self.git("rm", "-q", "--cached", "outputs/dots/R001-1.a2.json")
        self.git("commit", "-qm", "untrack correction")
        text = self.refused("dots", "verify-change", "--base", "HEAD")
        self.assertIn("no write grant for outputs/dots/R001-1.a2.json", text)
        self.assertTrue(narrowed)


class Notices(Base):
    """AC-02: the owner chooses a channel and recipient; one fixed message per event, never repeated."""
    use_git = True

    def enable(self, enabled=True, **notify):
        self.roster(lambda m: None)
        path = self.root / "agents/roster.json"
        members = json.loads(path.read_text())
        members.append({"id": "bell", "duty": "notifier", "platform": "Fictional chat", "pickup": "Manual",
                        "can_read": ["requests/*.json", "outputs/*/*.json", "reports/*.json"],
                        "can_write": ["notices/*.json"]})
        path.write_text(json.dumps(members))
        config = self.root / "config/owner.json"
        data = json.loads(config.read_text())
        data["notify"] = dict(dict(enabled=enabled, channel="Fictional chat", recipient="team room", by="bell"), **notify)
        config.write_text(json.dumps(data, ensure_ascii=False))
        return self.commit("owner turns notices on")

    def test_off_by_default_and_owner_only(self):
        self.refused("dots", "notice")
        self.enable(enabled=False)
        self.assertIn("Notices are off", self.refused("bell", "notice"))

    def test_link_as_recipient_is_rejected(self):
        self.enable(recipient="https://example.com/hook")
        self.assertIn("not a link", self.refused("bell", "notice"))

    def test_one_message_per_event_without_content(self):
        self.enable()
        self.dispatch()
        self.assertIn("No new notices", self.ok("bell", "notice"))
        self.deliver("dots", "R001-1", output="Secret draft text")
        base = self.commit("[dots] delivery")
        listed = self.ok("bell", "notice")
        self.assertIn("R001-1.delivered  R001-1 已交付，請對 muse 說 AC 開工", listed)
        self.assertNotIn("Secret", listed)
        self.assertNotIn("Fictional request", listed)
        claimed = self.ok("bell", "notice", "--claim", "R001-1.delivered")
        self.assertIn("team room", claimed)
        self.assertNotIn("Secret", claimed)
        self.assertIn("already claimed", self.refused("bell", "notice", "--claim", "R001-1.delivered"))
        self.assertIn("No new notices", self.ok("bell", "notice"))
        self.ok("bell", "verify-change", "--base", base)
        self.refused("dots", "verify-change", "--base", base)
        check(self.root)
        self.assertNotIn("team room", (self.root / "notices/R001-1.delivered.json").read_text())
        self.deliver("muse", "R001-2")
        self.assertIn("R001.collect  R001 可以收件了，請對 duet 說 AC 開工", self.ok("bell", "notice"))
        self.assertIn("not a current event", self.refused("bell", "notice", "--claim", "R001-9.delivered"))
        self.refused("dots", "notice", "--claim", "R001.collect")

    def test_records_hold_only_event_and_member(self):
        """Independent review: an edited message, an extra field or an invented event must not pass."""
        self.enable()
        self.dispatch()
        self.deliver("dots", "R001-1")
        base = self.commit("[dots] delivery")
        self.ok("bell", "notice", "--claim", "R001-1.delivered")
        record = self.root / "notices/R001-1.delivered.json"
        self.assertEqual(json.loads(record.read_text()), {"schema_version": 1, "event": "R001-1.delivered", "by": "bell"})
        good = record.read_text()
        bad = {"message": dict(schema_version=1, event="R001-1.delivered", by="bell", message="Any text"),
               "extra": dict(schema_version=1, event="R001-1.delivered", by="bell", channel="x"),
               "other author": dict(schema_version=1, event="R001-1.delivered", by="dots")}
        for name, data in bad.items():
            with self.subTest(name):
                record.write_text(json.dumps(data))
                self.refused("bell", "verify-change", "--base", base)
                with self.assertRaises(ValueError):
                    check(self.root)
        record.write_text(good)
        self.ok("bell", "verify-change", "--base", base)
        for fake in ("R001-99.delivered", "R001-2.delivered", "R001.reported", "R001.collect"):
            with self.subTest(fake):
                path = self.root / ("notices/%s.json" % fake)
                path.write_text(json.dumps(dict(schema_version=1, event=fake, by="bell")))
                self.refused("bell", "verify-change", "--base", base)
                with self.assertRaises(ValueError):
                    check(self.root)
                path.unlink()

    def test_parallel_with_a_block_is_one_collect_event(self):
        self.enable()
        self.dispatch(("dots", "A"), ("muse", "B"), mode="Parallel")
        self.ok("dots", "block", "--job", "R001-1", "--reason", "Missing source")
        self.assertIn("No new notices", self.ok("bell", "notice"))
        self.deliver("muse", "R001-2")
        listed = self.ok("bell", "notice")
        self.assertIn("R001.collect", listed)
        self.assertNotIn("delivered", listed)

    def test_message_shown_once_and_remote_rule(self):
        """Independent review: no second way to show the message; remote sends only after its own push."""
        config = self.root / "config/owner.json"
        self.enable()
        config.write_text(json.dumps(dict(json.loads(config.read_text()), sync="remote")))
        self.commit("owner syncs with a private remote")
        self.dispatch()
        self.deliver("dots", "R001-1")
        self.commit("[dots] delivery")
        claimed = self.ok("bell", "notice", "--claim", "R001-1.delivered")
        self.assertIn("Send only if that push succeeds", claimed)
        self.assertIn("R001-1 已交付，請對 muse 說 AC 開工", claimed)
        for _ in range(2):
            again = self.refused("bell", "notice", "--claim", "R001-1.delivered")
            self.assertIn("already claimed", again)
            self.assertNotIn("已交付", again)
        with self.assertRaises(SystemExit), contextlib.redirect_stderr(io.StringIO()):
            self.run_ac("bell", "notice", "--send", "R001-1.delivered")
        self.deliver("muse", "R001-2")
        listed = self.ok("bell", "notice")
        self.assertNotIn("R001-1", listed)
        self.assertIn("R001.collect", listed)

    def test_collect_notice_names_the_opener_or_the_lead_when_it_left(self):
        self.enable()
        self.ok("dots", "dispatch", "--request", "x", "--source", "x", "--constraints", "x", "--job", "muse", "x")
        self.deliver("muse", "R001-1")
        self.assertIn("請對 dots 說", self.ok("bell", "notice"))
        self.roster(lambda m: m["dots"].update(pickup=""))
        self.commit("owner disconnects dots")
        self.assertIn("請對 duet 說", self.ok("bell", "notice"))

    def test_sequence_block_still_reaches_the_lead(self):
        self.enable()
        self.dispatch(("dots", "A"), ("muse", "B"), ("dots", "C"))
        self.ok("dots", "block", "--job", "R001-1", "--reason", "Missing source")
        self.assertIn("R001.collect  R001 可以收件了，請對 duet 說 AC 開工", self.ok("bell", "notice"))
        base = self.commit("[dots] block")
        self.ok("bell", "notice", "--claim", "R001.collect")
        self.ok("bell", "verify-change", "--base", base)
        check(self.root)


if __name__ == "__main__":
    unittest.main()
