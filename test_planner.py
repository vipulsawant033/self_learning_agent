import unittest
from datetime import datetime
import planner as p


class PlannerTests(unittest.TestCase):
    def test_monday(self):
        tasks = p.course_tracker("AI Quiz 2099-01-06 5% 45 min\nML Assignment 2099-01-09 25% 240 min")
        data = dict(tasks=[dict(t, id=i, remaining_minutes=t["estimated_minutes"])
                           for i, t in enumerate(tasks)], busy=[],
                    availability=[dict(start="2099-01-05T18:00", end="2099-01-05T19:30")])
        plan, left = p.study_planner(data)
        self.assertEqual([t["remaining_minutes"] for t in left], [195])
        self.assertEqual(plan[0]["task_id"], 0)

    def test_windows_and_lecture(self):
        def window(a, b):
            return dict(start="2026-01-01T" + a, end="2026-01-01T" + b)

        lecture = p.course_tracker("Lecture 2026-01-01 11:00 15 min")[0]
        data = dict(tasks=[lecture], availability=[window("08:00", "10:30"),
                    window("10:10", "12:00")], busy=[window("10:20", "10:40")])
        now = datetime(2026, 1, 1, 10, 0, 10)
        slots = p.available_slots(data, now)
        self.assertEqual([(a.strftime("%H:%M"), b.strftime("%H:%M")) for a, b in slots],
                         [("10:01", "10:20"), ("10:40", "11:00"), ("11:15", "12:00")])
        lecture["lecture_status"] = "cancelled"
        self.assertEqual(len(p.available_slots(data, now)), 2)
        self.assertEqual(p.available_slots(data, datetime(2026, 1, 2)), [])

    def test_mid_slot_deadline(self):
        task = p.course_tracker("Quiz 2099-01-01 10:12 1.5 hours")[0]
        task.update(id=1, remaining_minutes=task["estimated_minutes"])
        data = dict(tasks=[task], busy=[], availability=[
            dict(start="2099-01-01T10:00", end="2099-01-01T11:00")])
        plan, left = p.study_planner(data)
        self.assertEqual(plan[0]["end"], task["due"])
        self.assertEqual(left[0]["remaining_minutes"], 78)
        self.assertEqual(task["remaining_minutes"], 90)

    def test_weight_tie(self):
        tasks = p.course_tracker("A Quiz 2099-01-01 50 marks\nB Quiz 2099-01-01 5%")
        for task in tasks:
            task["remaining_minutes"] = 60
        self.assertEqual(p.priority_agent(tasks, [])[0][0]["title"], "B")

    def test_invalid_inputs(self):
        for value in ["tomorrow", "2026-02-30", "2026-01-01 0 min", "2026-01-01 101%"]:
            with self.assertRaises(ValueError):
                p.course_tracker("Quiz " + value)
        with self.assertRaises(ValueError):
            p.add_window("busy", "2026-01-02", "2026-01-01")

    def test_cli(self):
        import subprocess
        import sys
        import tempfile
        from pathlib import Path

        with tempfile.TemporaryDirectory() as directory:
            def run(*args, answers=""):
                return subprocess.run([sys.executable, p.__file__, *args], input=answers,
                                      cwd=directory, capture_output=True, text=True, check=True).stdout

            Path(directory, "notice.txt").write_text("AI Assignment 2099-01-02 60 min")
            run("import-notice", "notice.txt", answers="y\n")
            run("available", "2099-01-01T18:00", "2099-01-01T19:00")
            self.assertIn("AI (#1)", run("plan"))
            self.assertNotIn("Suggested", run("log-work", "1", "60", "--remaining", "40"))
            self.assertIn("90 minutes", run("log-work", "1", "30", "--done"))
            self.assertEqual(run("plan"), "")
