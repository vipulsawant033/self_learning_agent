import io
import tempfile
import unittest
from contextlib import redirect_stdout
from datetime import date
from pathlib import Path
from unittest.mock import patch

import planner
import storage
from learning import accuracy, predict
from notices import course_tracker


class NoticeTests(unittest.TestCase):
    def parse(self, line):
        return course_tracker(line, date(2026, 12, 31))[0]

    def test_relative(self):
        task = self.parse("[ML] Problem set 2 due tomorrow at 8:30 pm, 10 percent, 1.5 hours")
        self.assertEqual(task["due"], "2027-01-01T20:30")
        self.assertEqual(task["subject"], "ML")
        self.assertEqual(task["kind"], "assignment")
        self.assertEqual(task["estimated_minutes"], 90)
        self.assertEqual(task["weight_unit"], "%")
        self.assertEqual(self.parse("AI Quiz next Thursday at noon")["due"], "2027-01-07T12:00")

    def test_dates(self):
        for phrase in ["December 31st, 2026 at 12 am", "31 Dec 2026", "2026-12-31T00:00",
                       "today at midnight"]:
            self.assertEqual(self.parse("Lecture " + phrase)["due"], "2026-12-31T00:00")

    def test_ambiguous(self):
        for phrase in ["today or tomorrow", "today at 25:00", "tomorrow 13 pm",
                       "today 10:00 to 11:00", "tomorrow at 7"]:
            with self.assertRaises(ValueError, msg=phrase):
                self.parse("Quiz " + phrase)


class LearningTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.notice = Path(temp.name, "notice.txt")
        self.enterContext(patch.object(storage, "DATA_FILE", Path(temp.name, "data.json")))
        self.enterContext(redirect_stdout(io.StringIO()))

    def add(self, line, answer="y"):
        self.notice.write_text(line, encoding="utf8")
        with patch("builtins.input", return_value=answer):
            planner.import_notice(self.notice)
        return storage.read_data()["tasks"][-1]

    def test_group_and_fallback(self):
        self.add("AI Assignment tomorrow 60 min")
        planner.log_work(1, 90)
        self.add("Math Assignment tomorrow 60 min", "o")
        planner.log_work(2, 30, done=True)
        data = storage.read_data()
        def estimate(line):
            return predict(data, course_tracker(line)[0])
        self.assertEqual(estimate("ai Homework tomorrow 2 hours")["minutes"], 180)
        self.assertEqual(estimate("Other Assignment tomorrow")["minutes"], 60)
        self.assertIsNone(estimate("AI Quiz tomorrow"))
        self.assertIsNone(estimate("AI Lecture tomorrow"))

    def test_saved_forecast_and_overrides(self):
        self.add("AI Quiz tomorrow")
        planner.log_work(1, 30, remaining=60)
        self.assertIsNone(predict(storage.read_data(), self.parse_quiz()))
        planner.log_work(1, 60)
        self.assertIn("No completed", accuracy(storage.read_data()))
        self.assertEqual(self.add("AI Quiz tomorrow")["remaining_minutes"], 90)
        planner.log_work(2, 80, done=True)
        self.assertIn("Original 20.0 minutes | Predicted 10.0 minutes",
                      accuracy(storage.read_data(), "ai"))
        self.assertIn("No completed", accuracy(storage.read_data(), "Math"))
        custom = self.add("AI Quiz tomorrow", "75")
        self.assertEqual(custom["remaining_minutes"], 75)
        self.assertEqual(custom["prediction"]["minutes"], 85)
        self.assertEqual(custom["original_minutes"], 60)

    def parse_quiz(self):
        return course_tracker("AI Quiz tomorrow")[0]
