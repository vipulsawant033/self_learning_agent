import tempfile
import unittest
from datetime import datetime, timedelta
from pathlib import Path
from unittest.mock import patch

import briefing
import storage


class BriefingTests(unittest.TestCase):
    def setUp(self):
        folder = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.enterContext(patch.object(storage, "DATA_FILE", folder / "study_data.json"))
        self.now = datetime(2028, 12, 31, 21)
        self.day = self.now.date() + timedelta(days=1)
        self.data = storage.read_data()
        self.data["tasks"].append(dict(id=1, title="AI", kind="quiz", due="2029-01-01T13:00",
                                      remaining_minutes=30, weight_unit=None))
        storage.save_data(self.data)

    def test_next_day_and_stale(self):
        original = storage.DATA_FILE.read_bytes()
        briefing.prepare(self.now)
        result = briefing.cached(self.data, self.day)
        self.assertEqual(result["day"], "2029-01-01")
        self.assertIn("30 more minutes", result["risks"][0])
        self.assertTrue(result["sections"][0]["reason"])
        self.assertEqual(original, storage.DATA_FILE.read_bytes())
        self.data["tasks"].clear()
        self.assertTrue(briefing.cached(self.data, self.day)["stale"])

    def test_two_dates(self):
        briefing.prepare(self.now, today=True)
        briefing.prepare(self.now)
        self.assertIsNotNone(briefing.cached(self.data, self.now.date()))
        self.assertIsNotNone(briefing.cached(self.data, self.day))
        self.assertIsNone(briefing.cached(self.data, self.day + timedelta(days=1)))
