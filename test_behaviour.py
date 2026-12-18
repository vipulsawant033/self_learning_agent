import io
import tempfile
import unittest
from contextlib import redirect_stdout
from datetime import datetime, timedelta
from pathlib import Path
from unittest.mock import patch

import behaviour as b
import planner
import storage


class BehaviourTests(unittest.TestCase):
    def setUp(self):
        folder = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.enterContext(patch.object(storage, "DATA_FILE", folder / "data.json"))
        self.now = datetime(2026, 12, 31, 18)
        self.data = storage.read_data()

    def cli(self, *args):
        with patch("sys.argv", ["planner.py", *args]), redirect_stdout(io.StringIO()) as out:
            planner.main()
        return out.getvalue()

    def test_memory(self):
        self.cli("plan")
        self.assertFalse(storage.DATA_FILE.exists())
        self.cli("memory", "track", "on")
        self.cli("plan")
        self.cli("ask", "Show my PRIVATE_STUFF lecture notes")
        self.assertNotIn("PRIVATE_STUFF", storage.DATA_FILE.read_text())
        self.assertIn("revision", self.cli("memory", "list"))
        self.cli("memory", "correct", "2", "lectures")
        self.cli("memory", "forget", "1")
        self.assertEqual([e["topic"] for e in storage.read_data()["interactions"]], ["lectures"])
        self.cli("tomorrow")
        self.cli("feedback", "lectures", "useful")
        self.assertEqual(storage.read_data()["forecasts"][0]["votes"], {"lectures": 1})
        self.cli("memory", "clear", "--yes")
        self.assertEqual(storage.read_data(), self.data)

    def test_frequency(self):
        for _ in range(10):
            b.remember(self.data, "plan", self.now)
        b.remember(self.data, "revision", self.now - timedelta(days=6))
        b.remember(self.data, "progress", self.now + timedelta(days=1))
        b.remember(self.data, "lectures", self.now - timedelta(days=56))
        rows, _ = b.forecast(self.data, self.now)
        self.assertEqual([row[1] for row in rows], ["revision", "plan"])
        self.assertIn("evening", rows[0][2])
        self.assertEqual(rows[1][0], 1)

    def test_followup(self):
        b.remember(self.data, "plan", self.now - timedelta(days=3))
        b.remember(self.data, "progress", self.now - timedelta(days=2))
        b.remember(self.data, "plan", self.now)
        rows, _ = b.forecast(self.data, self.now)
        self.assertEqual(rows[0][1], "progress")
        self.assertIn("followed similar days", rows[0][2])

    def test_no_history(self):
        self.assertFalse(b.forecast(self.data, self.now)[0])
        self.data["tasks"] = [dict(id=1, kind="lecture", title="ML", due="2027-01-01T09:00",
                                   estimated_minutes=60)]
        rows, details = b.forecast(self.data, self.now)
        self.assertEqual(rows[0][1], "lectures")
        self.assertIn("09:00 ML", details["lectures"][0])
        self.data["tasks"][0]["lecture_status"] = "cancelled"
        self.assertFalse(b.forecast(self.data, self.now)[0])

    def test_first_forecast(self):
        with redirect_stdout(io.StringIO()) as out:
            b.remember(self.data, "plan", self.now)
            b.predict_tomorrow(self.data, self.now)
            b.remember(self.data, "progress", self.now)
            b.predict_tomorrow(self.data, self.now)
            b.remember(self.data, "progress", self.now + timedelta(days=1))
            b.report(self.data, self.now.date() + timedelta(days=1))
            self.assertIn("No finished", out.getvalue())
            b.report(self.data, self.now.date() + timedelta(days=2))
            self.assertIn("any suggestion matched 0/1", out.getvalue())
        self.assertEqual(len(self.data["forecasts"]), 1)

    def test_feedback(self):
        b.remember(self.data, "plan", self.now)
        b.remember(self.data, "revision", self.now)
        self.data["forecasts"] = [dict(day="2026-12-31", votes={"revision": 1})]
        self.assertEqual(b.forecast(self.data, self.now)[0][0][1], "revision")

    def test_topics(self):
        for question, topic in [("What is due tomorrow?", "deadlines"),
                                ("Which lectures today?", "lectures"),
                                ("What should I study?", "plan"),
                                ("How much have I completed?", "progress")]:
            self.assertEqual(b.classify(question), topic)
        with self.assertRaises(ValueError):
            b.classify("hello")
