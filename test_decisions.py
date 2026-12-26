import unittest
from copy import deepcopy
from datetime import datetime

import decisions
from scheduling import study_planner


class DecisionTests(unittest.TestCase):
    now = datetime(2027, 1, 1, 18)

    def setUp(self):
        self.data = dict(tasks=[
            dict(id=1, title="Quiz A", subject="AI", kind="quiz", due="2027-01-01T20:00",
                 remaining_minutes=30, estimated_minutes=30, weight_unit=None),
            dict(id=2, title="Quiz B", subject="Statistics", kind="quiz", due="2027-01-01T20:04",
                 remaining_minutes=30, estimated_minutes=30, weight_unit=None)],
            availability=[dict(start="2027-01-01T18:00", end="2027-01-01T20:30")],
            busy=[], history=[])

    def test_feedback_changes_similar_priority_without_changing_tasks(self):
        original = deepcopy(self.data["tasks"])
        self.assertEqual(study_planner(self.data, self.now)[0][0]["task_id"], 1)
        decisions.record(self.data, 2, "helpful", self.now)
        plan, _ = study_planner(self.data, self.now)
        self.assertEqual(plan[0]["task_id"], 2)
        self.assertIn("feedback priority", plan[0]["reason"])
        self.assertEqual(self.data["tasks"], original)
        decisions.record(self.data, 2, "incorrect", self.now)
        self.assertEqual(study_planner(self.data, self.now)[0][0]["task_id"], 1)

    def test_deferral_splits_blocks_and_restore(self):
        self.data["busy"] = [dict(start="2027-01-01T18:20", end="2027-01-01T18:40")]
        self.data["availability"].append(dict(start="2027-01-01T18:30", end="2027-01-01T19:00"))
        decisions.record(self.data, 1, "reschedule", self.now, "2027-01-01T19:10")
        plan, _ = study_planner(self.data, self.now)
        self.assertTrue(all(b["start"] >= "2027-01-01T19:10" for b in plan if b["task_id"] == 1))
        self.assertTrue(all(b["end"] <= "2027-01-01T18:20" or b["start"] >= "2027-01-01T18:40"
                            for b in plan))
        decisions.record(self.data, 1, "restore", self.now)
        self.assertEqual(study_planner(self.data, self.now)[0][0]["task_id"], 1)

    def test_skip_deadline_and_cancelled_lecture(self):
        self.data["tasks"].append(dict(id=3, title="Lecture", kind="lecture", due="2027-01-01T18:00",
                                       estimated_minutes=60, lecture_status="cancelled"))
        decisions.record(self.data, 1, "skip", self.now)
        plan, left = study_planner(self.data, self.now)
        self.assertEqual(plan[0]["start"], "2027-01-01T18:00")
        self.assertEqual([t["id"] for t in left], [1])
        self.assertEqual(decisions.policy(self.data, datetime(2027, 1, 2))[0], {})
        with self.assertRaises(ValueError):
            decisions.record(self.data, 2, "reschedule", self.now, "2027-01-01T20:04")
        with self.assertRaises(ValueError):
            decisions.record(self.data, 3, "skip", self.now)
        self.data["tasks"][0]["due"] = "2027-01-01T18:12"
        decisions.record(self.data, 2, "helpful", self.now)
        decisions.record(self.data, 1, "restore", self.now)
        plan, _ = study_planner(self.data, self.now)
        self.assertEqual(plan[0]["task_id"], 1)
        self.assertEqual(plan[0]["end"], "2027-01-01T18:12")

    def test_feedback_cannot_jump_protected_deadlines(self):
        for due, later, needed in (("19:00", "19:01", 10), ("19:40", "19:42", 95)):
            with self.subTest(due=due):
                self.setUp()
                self.data["tasks"][0].update(due="2027-01-01T"+due, remaining_minutes=needed)
                self.data["tasks"][1].update(due="2027-01-01T"+later, remaining_minutes=10)
                decisions.record(self.data, 2, "helpful", self.now)
                self.assertEqual(study_planner(self.data, self.now)[0][0]["task_id"], 1)

    def test_history_snapshots_and_later_logs(self):
        decisions.save_plan(self.data, self.now)
        count = len(self.data["decisions"])
        decisions.save_plan(self.data, self.now)
        self.assertEqual(len(self.data["decisions"]), count)
        self.data["history"].append(dict(task_id=1, actual_minutes=20, logged_at="2027-01-01T18:30"))
        self.data["tasks"][0]["completed_at"] = "2027-01-01T18:30"
        row = next(r for r in decisions.history(self.data) if r["task_id"] == 1)
        self.assertEqual(row["later_minutes"], 20)
        self.assertTrue(row["completed_later"])
        self.assertIn("reason", row["block"])

    def test_same_minute_work_is_observed(self):
        import storage
        import planner
        from pathlib import Path
        from tempfile import TemporaryDirectory
        from unittest.mock import patch
        with TemporaryDirectory() as folder, patch.object(storage, "DATA_FILE", Path(folder)/"data.json"):
            decisions.record(self.data, 1, "helpful", self.now.replace(second=10, microsecond=100))
            storage.save_data(self.data)
            with patch.object(planner, "datetime") as clock:
                clock.now.return_value = self.now.replace(second=10, microsecond=200)
                planner.log_work(1, 10)
            report = decisions.report(storage.read_data())
            self.assertEqual((report["worked"], report["minutes"]), (1, 10))

    def test_legacy_and_expired_feedback(self):
        self.assertEqual(decisions.policy(self.data, self.now), ({}, []))
        decisions.record(self.data, 2, "helpful", self.now)
        self.assertEqual(decisions.policy(self.data, datetime(2027, 1, 16))[1], [])

    def test_cli_decisions(self):
        import json
        import subprocess
        import sys
        from datetime import timedelta
        from pathlib import Path
        from tempfile import TemporaryDirectory
        import planner
        start = datetime.now().replace(second=0, microsecond=0) + timedelta(hours=1)
        self.data["availability"] = [dict(start=start.isoformat(timespec="minutes"),
                                         end=(start+timedelta(hours=2)).isoformat(timespec="minutes"))]
        for task in self.data["tasks"]:
            task["due"] = (start+timedelta(hours=3)).isoformat(timespec="minutes")
        with TemporaryDirectory() as folder:
            path = Path(folder)/"study_data.json"
            path.write_text(json.dumps(self.data), encoding="utf8")
            def run(*args):
                return subprocess.run([sys.executable, "-X", "utf8", planner.__file__, *args],
                                      cwd=folder, check=True, capture_output=True, encoding="utf8").stdout
            run("save-plan")
            run("decide", "1", "helpful")
            run("decide", "1", "skip")
            run("decide", "1", "restore")
            self.assertIn("Rated tasks 1", run("decisions"))
            actions = [e["action"] for e in json.loads(path.read_text(encoding="utf8"))["decisions"]]
            self.assertTrue({"proposed", "helpful", "skip", "restore"} <= set(actions))
