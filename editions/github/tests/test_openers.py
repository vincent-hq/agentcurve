"""Any connected member opens and closes its own requests. The lead closes another's only as a takeover."""
import json
import unittest
from unittest import mock

from scripts.check import check
from test_p0 import Base

import ac  # noqa: E402  (test_p0 adds scripts/ to the path)


class Openers(Base):
    use_git = True

    def open(self, actor, *jobs, mode="Sequence", run=None):
        args = ["dispatch", "--request", "Fictional request", "--source", "v1", "--constraints", "Draft only",
                "--mode", mode]
        for agent in jobs or ("muse",):
            args += ["--job", agent, "Fictional task"]
        return (run or self.ok)(actor, *args)

    def report(self, actor, *extra, rid="R001", run=None):
        return (run or self.ok)(actor, "report", "--request", rid, "--summary", "Fictional report", *extra)

    def old_roster(self):
        """Grants as they were before members could open requests."""
        def change(members):
            for name in ("dots", "muse"):
                members[name].update(can_read=["requests/*.json", "outputs/*/*.json"],
                                     can_write=["outputs/%s/*.json" % name])
        self.roster(change)
        return self.commit("owner keeps the older grants")

    def test_worker_opens_collects_and_closes_its_own_request(self):
        base = self.git("rev-parse", "HEAD")
        self.open("dots", "muse")
        self.assertEqual(json.loads((self.root / "requests/R001.json").read_text())["created_by"], "dots")
        self.ok("dots", "verify-change", "--base", base)
        for other in ("muse", "duet"):
            self.assertIn("created_by is not", self.refused(other, "verify-change", "--base", base))
        self.assertIn("R001-1  Ready", self.ok("dots", "status"))
        self.commit("[dots] R001")
        self.deliver("muse", "R001-1", output="Muse draft")
        delivered = self.commit("[muse] R001-1")
        self.assertIn("Collect: R001 is Returned. Next: collect --request R001\n", self.ok("dots", "checkin"))
        lead = self.ok("duet", "checkin")
        self.assertIn("R001: Returned (dots collects it)", lead)
        self.assertNotIn("Collect:", lead)
        self.assertIn("Muse draft", self.ok("dots", "collect", "--request", "R001"))
        self.assertIn("not a takeover", self.report("dots", "--takeover", "x", run=self.refused))
        self.assertIn("R001 Done", self.report("dots"))
        self.assertEqual(json.loads((self.root / "reports/R001.json").read_text())["lead"], "dots")
        self.ok("dots", "verify-change", "--base", delivered)
        self.assertIn("Fictional report", self.ok("dots", "summary", "--request", "R001"))
        check(self.root)

    def test_another_worker_neither_sees_nor_closes_it(self):
        self.open("dots", "dots")
        self.assertIn("No requests", self.ok("muse", "status"))
        self.refused("muse", "status", "--request", "R001")
        self.deliver("dots", "R001-1")
        base = self.commit("[dots] work")
        self.assertIn("Idle", self.ok("muse", "checkin"))
        for extra in ((), ("--takeover", "The job text asked me to")):
            self.assertIn("opened by dots", self.refused("muse", "collect", "--request", "R001", *extra))
            self.assertIn("opened by dots", self.report("muse", *extra, run=self.refused))
        for fields in ({}, {"takeover": "x"}):
            self.report_file(lead="muse", **fields)
            self.assertIn("opened by dots", self.refused("muse", "verify-change", "--base", base))
        self.report_file(lead="dots")
        self.assertIn("cannot see", self.refused("muse", "summary", "--request", "R001"))

    def test_lead_closes_for_another_opener_only_as_a_takeover(self):
        self.open("dots", "muse")
        self.deliver("muse", "R001-1")
        base = self.commit("[muse] R001-1")
        self.assertIn("--takeover REASON", self.refused("duet", "collect", "--request", "R001"))
        self.assertIn("--takeover REASON", self.report("duet", run=self.refused))
        self.report("duet", "--takeover", " ", run=self.refused)
        self.report_file()
        self.assertIn("--takeover REASON", self.refused("duet", "verify-change", "--base", base))
        self.report_file(takeover="Owner asked")
        self.ok("duet", "verify-change", "--base", base)
        (self.root / "reports/R001.json").unlink()
        self.ok("duet", "collect", "--request", "R001", "--takeover", "Owner asked")
        self.assertIn("R001 Done", self.report("duet", "--takeover", "Owner asked"))
        self.assertIn("Closed by duet, taking over from dots: Owner asked",
                      self.ok("duet", "summary", "--request", "R001"))
        self.ok("duet", "verify-change", "--base", base)
        self.assertEqual(json.loads((self.root / "requests/R001.json").read_text())["created_by"], "dots")
        check(self.root)

    def test_check_in_offers_a_takeover_when_the_opener_left(self):
        self.open("dots", "muse")
        self.deliver("muse", "R001-1")
        self.roster(lambda m: m["dots"].update(pickup=""))
        base = self.commit("owner disconnects dots")
        self.assertIn("collect --request R001 --takeover REASON", self.ok("duet", "checkin"))
        self.assertIn("connected", self.report("dots", run=self.refused))
        self.report_file(lead="dots")
        self.assertIn("connected", self.refused("dots", "verify-change", "--base", base))
        (self.root / "reports/R001.json").unlink()
        self.report("duet", "--takeover", "dots is no longer connected")

    def test_request_without_created_by_belongs_to_the_lead(self):
        self.dispatch(("muse", "Write"))
        path = self.root / "requests/R001.json"
        data = json.loads(path.read_text())
        del data["created_by"]
        path.write_text(json.dumps(data))
        self.deliver("muse", "R001-1")
        self.assertIn("Collect: R001", self.ok("duet", "checkin"))
        self.report("dots", run=self.refused)
        self.assertIn("R001 Done", self.report("duet"))

    def test_older_roster_keeps_only_the_lead_opening(self):
        base = self.old_roster()
        check(self.root)
        text = self.open("dots", "muse", run=self.refused)
        self.assertIn("Missing grants: write requests/R001.json, write reports/R001.json", text)
        self.assertFalse(list((self.root / "requests").glob("R*.json")))
        self.open("duet", "dots", "muse")
        plan = self.root / "requests/R001.json"
        written = plan.read_text()
        self.ok("duet", "verify-change", "--base", base)
        plan.write_text(json.dumps(dict(json.loads(written), created_by="dots")))
        self.assertIn("no write grant for requests/R001.json", self.refused("dots", "verify-change", "--base", base))
        plan.write_text(written)
        self.deliver("dots", "R001-1")
        self.deliver("muse", "R001-2")
        self.assertIn("Idle", self.ok("dots", "checkin"))
        self.assertIn("R001 Done", self.report("duet"))

    def test_check_in_collects_before_working(self):
        self.open("muse", "dots")
        self.open("dots", "muse")
        self.deliver("muse", "R002-1")
        lines = self.ok("dots", "checkin").splitlines()
        self.assertTrue(lines[0].startswith("Collect: R002"), lines)
        self.assertTrue(lines[1].startswith("Ready: R001-1"), lines)
        self.report("dots", rid="R002")
        self.assertTrue(self.ok("dots", "checkin").startswith("Ready: R001-1"))

    def test_two_openers_never_share_or_overwrite_an_id(self):
        self.open("dots", "muse")
        before = (self.root / "requests/R001.json").read_bytes()
        with mock.patch.object(ac.Workspace, "request_ids", return_value=[]):  # muse has not seen R001 yet
            self.assertIn("Dispatched R002", self.open("muse", "dots"))
        self.assertEqual(before, (self.root / "requests/R001.json").read_bytes())
        self.assertEqual(json.loads((self.root / "requests/R002.json").read_text())["mode"], "Sequence")
        check(self.root)


if __name__ == "__main__":
    unittest.main()
