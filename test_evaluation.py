import tempfile
import unittest
from datetime import datetime
from pathlib import Path
from unittest.mock import patch

import evaluation
import planner
import storage


class EvaluationTests(unittest.TestCase):
    def setUp(self):
        folder = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.enterContext(patch.object(storage, "DATA_FILE", folder / "study_data.json"))
        self.data = storage.read_data()
        self.now = datetime(2026, 12, 21, 10)

    def task(self, remaining=60, due="2026-12-20T09:00", **extra):
        task = dict(id=len(self.data["tasks"])+1, kind="quiz", title="AI", weight_unit=None,
                    remaining_minutes=remaining, estimated_minutes=60, due=due, **extra)
        self.data["tasks"].append(task)
        return task

    def test_deadlines_and_future_capacity(self):
        self.task(0, completed_at="2026-12-20T09:00")
        self.task(0, completed_at="2026-12-20T09:01")
        self.task(0)
        self.task()
        self.task(due="2026-12-21T10:45")
        self.data["availability"].append(dict(start="2026-12-21T09:00", end="2026-12-21T11:00"))
        self.assertEqual(evaluation.schedule_metrics(self.data, self.now),
                         dict(on_time=1, late=1, overdue=1, unknown=1, assessed=3,
                              needed=60, scheduled=45))

    def test_completion_after_revised_estimate(self):
        self.task()
        storage.save_data(self.data)
        planner.log_work(1, 60, remaining=20)
        self.assertNotIn("completed_at", storage.read_data()["tasks"][0])
        planner.log_work(1, 15, done=True)
        data = storage.read_data()
        self.assertEqual(data["tasks"][0]["completed_at"], data["history"][-1]["logged_at"])

    def test_frozen_forecasts(self):
        self.data.update(forecasts=[
            dict(day="2026-12-18", topics=["lectures"]),
            dict(day="2026-12-19", topics=["plan", "revision"], latest=["revision"]),
            dict(day="2026-12-21", topics=["plan"])],
            interactions=[dict(time="2026-12-19T13:00", topic="revision"),
                          dict(time="2026-12-21T09:00", topic="plan")])
        self.task(0, original_minutes=60, prediction={"minutes": 85})
        self.data["history"].append(dict(task_id=1, actual_minutes=90))
        result = evaluation.report(self.data, self.now)
        self.assertIn("Original 30.0, predicted 5.0", result["Effort"])
        self.assertIn("0/1", result["Questions"])
        self.assertIn("1/1", result["Questions"])
        self.assertIn("Excluded days without queries 1", result["Questions"])

    def test_empty_report(self):
        self.assertNotIn("0/0", str(evaluation.report(self.data, self.now)))
        self.task(due="2026-12-22T08:00")
        self.assertIn("60 more minutes", evaluation.report(self.data, self.now)["Next steps"])

    def test_fallback_and_recovery(self):
        from learning import predict
        target = self.task()
        for i in range(3):
            task = self.task(0, prediction=dict(minutes=120))
            self.data["history"].append(dict(task_id=task["id"], actual_minutes=70))
            result = predict(self.data, target)
            self.assertEqual(result["fallback"], i == 2)
        self.assertEqual(result["minutes"], 60)
        self.assertEqual(result["candidate"], 70)
        for _ in range(8):
            task = self.task(0, prediction=result)
            self.data["history"].append(dict(task_id=task["id"], actual_minutes=70))
            result = predict(self.data, target)
        self.assertFalse(result["fallback"])
        self.assertEqual(result["minutes"], 70)
        self.assertEqual(result["compared"], 8)

    def test_query_reranking(self):
        from behaviour import legacy_forecast as forecast
        self.data.update(forecasts=[], interactions=[])
        for day in ["2026-12-15", "2026-12-16", "2026-12-17"]:
            self.data["forecasts"].append(dict(day=day, topics=["plan", "progress"]))
            self.data["interactions"].append(dict(time=day+"T10:00", topic="progress"))
        self.data["interactions"].append(dict(time="2026-12-21T09:00", topic="plan"))
        rows, _ = forecast(self.data, self.now)
        self.assertIn("matched 3/3", rows[0][2])
        self.assertIn("matched 0/3", rows[1][2])
        self.assertEqual(rows[1][0], 0.75)

    def test_dashboard_matches_cli_and_distinguishes_raw_model(self):
        from dashboard import snapshot
        self.task(0, original_minutes=60, prediction=dict(minutes=60, candidate=95, fallback=True))
        self.data["history"].append(dict(task_id=1, actual_minutes=65))
        report = evaluation.report(self.data, self.now)
        self.assertEqual(snapshot(self.data, self.now)["evaluation"], report)
        self.assertIn("predicted 5.0, raw model 30.0", report["Effort"])
