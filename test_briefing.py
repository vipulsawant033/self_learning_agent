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

    def test_worker_before_after_and_restart(self):
        at = self.now.time()
        earlier = self.now - timedelta(minutes=1)
        self.assertEqual(briefing.refresh(earlier, at), [earlier.date()])
        self.assertEqual(briefing.refresh(self.now, at), [self.day])
        self.assertEqual(briefing.refresh(self.now, at), [])
        self.assertEqual(briefing.refresh(self.now + timedelta(hours=10), at), [])
        self.data["tasks"].clear()
        storage.save_data(self.data)
        self.assertEqual(briefing.refresh(self.now + timedelta(hours=10), at), [self.day])
        self.assertEqual(briefing.cached(self.data, self.day)["risks"], [])

    def test_missed_evening(self):
        morning = self.now + timedelta(hours=10)
        self.assertEqual(briefing.refresh(morning, self.now.time()), [self.day])
        self.assertFalse(any(s["reason"] for s in briefing.cached(self.data, self.day)["sections"]))

    def test_cli_and_clear(self):
        import planner
        from contextlib import redirect_stdout
        from io import StringIO
        with patch("sys.argv", ["planner.py", "briefing-worker", "--at", "00:00", "--once"]):
            with redirect_stdout(StringIO()):
                planner.main()
        self.assertEqual(len(list(storage.DATA_FILE.parent.glob("study-briefing-*.json"))), 2)
        with patch("sys.argv", ["planner.py", "memory", "clear", "--yes"]):
            with redirect_stdout(StringIO()):
                planner.main()
        self.assertFalse(list(storage.DATA_FILE.parent.glob("study-briefing-*.json")))
        self.assertEqual(storage.read_data(), self.data)

    def test_dashboard(self):
        import dashboard
        from datetime import date
        dashboard.change({"action": "prepare-tomorrow"})
        view = dashboard.snapshot(self.data)
        self.assertIsNone(view["briefings"][0])
        self.assertEqual(view["briefings"][1]["day"], (date.today()+timedelta(days=1)).isoformat())
        self.assertEqual(storage.read_data(), self.data)
        self.assertNotIn("source", view["briefings"][1])

    def test_early_preview_does_not_skip_evening(self):
        briefing.prepare(self.now - timedelta(hours=10))
        self.assertIn(self.day, briefing.refresh(self.now, self.now.time()))
        self.assertEqual(briefing.cached(self.data, self.day)["prepared"], "2028-12-31T21:00")

    def test_background_worker_stops_with_dashboard(self):
        from threading import Event, Thread
        ready = Event()
        stop = Event()
        original = briefing.refresh

        def observe(now, at):
            days = original(now, at)
            ready.set()
            return days

        with patch.object(briefing, "refresh", observe):
            thread = Thread(target=briefing.worker, args=(self.now.time(), False, stop), daemon=True)
            thread.start()
            try:
                self.assertTrue(ready.wait(5))
            finally:
                stop.set()
                thread.join(5)
            self.assertFalse(thread.is_alive())
