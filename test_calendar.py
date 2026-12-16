import io
import tempfile
import unittest
from contextlib import redirect_stdout
from datetime import datetime, timezone
from pathlib import Path
from unittest.mock import patch

import calendar_io
import planner
import storage


class CalendarTests(unittest.TestCase):
    def setUp(self):
        folder = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.file = folder / "meetings.ics"
        self.output = folder / "study-plan.ics"
        self.enterContext(patch.object(storage, "DATA_FILE", folder / "study_data.json"))
        self.enterContext(patch.object(calendar_io, "OUTPUT", self.output))
        self.log = self.enterContext(redirect_stdout(io.StringIO()))
        task = planner.course_tracker("AI Quiz 2099-02-01 60 min")[0]
        task.update(id=1, remaining_minutes=60)
        storage.save_data(dict(tasks=[task], history=[], availability=[], busy=[]))
        self.cli("available", "2099-01-01T18:00", "2099-01-01T19:30")

    def cli(self, *args):
        with patch("sys.argv", ["planner.py", *map(str, args)]):
            planner.main()

    def meeting(self, extra=""):
        self.file.write_text("BEGIN:VCALENDAR\nBEGIN:VEVENT\nDTSTART:20990101T180000\n"
                             "DTEND:20990101T184500\n" + extra + "END:VEVENT\nEND:VCALENDAR\n")

    def test_automatic_replan(self):
        self.cli("auto-calendar", "on", "--reminder", "10")
        self.assertIn("TRIGGER:-PT10M", self.output.read_text())
        self.meeting()
        self.cli("import-calendar", self.file)
        self.assertIn("DTSTART:20990101T184500", self.output.read_text())
        self.assertIn("needs 15 more minutes", self.log.getvalue())
        self.cli("import-calendar", self.file)
        self.assertEqual(len(storage.read_data()["calendar_busy"]), 1)
        self.cli("busy", "2099-01-01T18:00", "2099-01-01T18:10")
        self.meeting("STATUS:CANCELLED\n")
        self.cli("import-calendar", self.file)
        self.assertIn("DTSTART:20990101T181000", self.output.read_text())
        self.cli("log-work", 1, 60)
        self.assertNotIn("VEVENT", self.output.read_text())

    def test_failed_snapshot(self):
        self.meeting()
        planner.import_calendar(self.file)
        before = storage.read_data()
        for extra in ("RRULE:FREQ=WEEKLY\n", "DURATION:PT1H\n"):
            self.meeting(extra)
            with self.assertRaises(ValueError):
                planner.import_calendar(self.file)
            self.assertEqual(storage.read_data(), before)

    def test_export(self):
        data = storage.read_data()
        data["tasks"][0]["title"] = "a,b;c" + "é" * 80
        calendar_io.export(data, self.output, 0)
        content = self.output.read_bytes()
        self.assertNotIn(b"VALARM", content)
        self.assertIn(b"a\\,b\\;c", content)
        self.assertTrue(content.endswith(b"END:VCALENDAR\r\n"))
        for line in content.split(b"\r\n"):
            self.assertLessEqual(len(line), 75)
            line.decode()
        with self.assertRaises(FileExistsError):
            calendar_io.export(data, self.output, 10)
        with self.assertRaises(ValueError):
            planner.import_calendar(self.output)

    def test_disable_refresh(self):
        self.cli("auto-calendar", "on")
        before = self.output.read_bytes()
        self.cli("auto-calendar", "off")
        self.cli("log-work", 1, 60)
        self.assertEqual(before, self.output.read_bytes())

    def test_all_day_and_utc(self):
        self.file.write_text("BEGIN:VCALENDAR\nBEGIN:VEVENT\nDTSTART;VALUE=DATE:20990101\n"
                             "END:VEVENT\nEND:VCALENDAR")
        self.assertEqual(calendar_io.read_busy(self.file)[0]["end"], "2099-01-02T00:00")
        self.meeting("TRANSP:TRANSPARENT\n")
        self.assertEqual(calendar_io.read_busy(self.file), [])
        expected = datetime(2026, 1, 1, tzinfo=timezone.utc).astimezone().replace(tzinfo=None)
        self.assertEqual(calendar_io.local_time("DTSTART", "20260101T000000Z"), expected)

    def test_invalid_settings(self):
        with self.assertRaises(ValueError):
            calendar_io.render([], -1)
        self.output.write_text("other calendar")
        with self.assertRaises(ValueError):
            calendar_io.export(storage.read_data(), self.output, 15, replace=True)
        self.assertEqual(self.output.read_text(), "other calendar")
