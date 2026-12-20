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
