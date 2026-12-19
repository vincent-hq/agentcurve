"""Run the shared protocol cases (protocol/cases.json) on the GitHub evaluator."""
import json
import sys
import unittest

from scripts.check import ROOT

sys.path.insert(0, str(ROOT / "scripts"))
import workflow  # noqa: E402

SHARED = json.loads((ROOT / "protocol/cases.json").read_text(encoding="utf-8"))


def reply(kind, jid):
    full = {"output": "output", "rationale": "source", "open_questions": "None"}
    return {
        "none": None,
        "submitted": dict(full, reply_id=jid, status="Submitted"),
        "blocked": {"reply_id": jid, "status": "Blocked", "open_questions": "reason"},
        "wrong_reply_id": dict(full, reply_id="wrong", status="Submitted"),
        "incomplete": {"reply_id": jid, "status": "Submitted", "open_questions": "reason"},
    }[kind]


def build(case, rid="R001"):
    defaults = SHARED["defaults"]
    request = {"id": rid, "mode": case["mode"],
               "dispatch": case.get("dispatch", defaults["dispatch"]),
               "job_count": case.get("job_count", len(case["steps"])), "jobs": []}
    for field in workflow.REQUIRED:
        if field not in case.get("omit", []):
            request[field] = defaults[field]
    replies = []
    for n, step in enumerate(case["steps"], 1):
        if isinstance(step, dict):
            agent, kind, fixes = step["agent"], step["reply"], step.get("corrections", [])
            assignment = step.get("assignment", defaults["assignment"])
        else:
            agent, kind, fixes = step[0], step[1], []
            assignment = step[2] if len(step) > 2 else defaults["assignment"]
        jid = "%s-%d" % (rid, n)
        job = {"id": jid, "agent": agent, "assignment": assignment}
        request["jobs"].append(job)
        corrections = []
        for attempt, fix in enumerate(fixes, 2):
            record = dict(reply(fix["reply"], jid), agent=fix.get("agent", agent), corrects=jid,
                          attempt=fix.get("attempt", attempt), reason=fix.get("reason", "Fix"))
            corrections.append((record["attempt"], record))
        replies.append(workflow.resolve(job, reply(kind, jid), corrections)[0])
    report = {"reply_id": rid, "report": "summary"} if case.get("report") else None
    return request, replies, report


class SharedCases(unittest.TestCase):
    def test_cases_cover_the_design(self):
        covered = {c for case in SHARED["cases"] for c in case["covers"]}
        for topic in ("five steps", "repeat member", "parallel", "blocked", "wrong reply",
                      "early delivery", "repeat check-in", "close", "duplicate ID",
                      "unregistered member", "incomplete plan", "correction", "limit", "overreach",
                      "duplicate submission", "no overwrite"):
            self.assertIn(topic, covered)

    def test_shared_cases(self):
        for case in SHARED["cases"]:
            with self.subTest(case["id"]):
                request, replies, report = build(case)
                results = {repr(workflow.evaluate(request, replies, SHARED["team"], report))
                           for _ in range(case.get("repeat", 1))}
                self.assertEqual(len(results), 1)
                progress, _, states = workflow.evaluate(request, replies, SHARED["team"], report)
                self.assertEqual(progress, case["expect"]["progress"])
                self.assertEqual(states, case["expect"]["jobs"])

    def test_malformed_input_is_invalid_not_a_crash(self):
        team = SHARED["team"]
        self.assertEqual(workflow.evaluate({"id": "R001", "dispatch": "Sent", "jobs": "x"}, [], team)[0], "Invalid")
        case = SHARED["cases"][0]
        request, replies, _ = build(case)
        replies[0] = ["not", "a", "reply"]
        self.assertEqual(workflow.evaluate(request, replies, team)[2][0], "Invalid")
        request["jobs"][1]["id"] = "R001-9"
        self.assertEqual(workflow.evaluate(request, replies, team)[0], "Invalid")


if __name__ == "__main__":
    unittest.main()
