import unittest

from behaviour import QUESTIONS
from simulation import DEFAULTS, options, replay, simulate


class SimulationTests(unittest.TestCase):
    def test_settings_and_reproducibility(self):
        for invalid in ({"meeting": 0}, {"feedback": 1}, {"routine": True},
                        {"vote": 0}, {"extra": 1}):
            with self.assertRaises(ValueError):
                options(invalid)
        self.assertEqual(options({"meeting": None})["meeting"], None)
        first = replay(DEFAULTS)
        self.assertEqual(first, replay(DEFAULTS))
        self.assertEqual(len(first), 30)
        self.assertIsNone(first[0]["predicted"])
        self.assertEqual(first[-1]["observed"], 29)

    def test_meeting_urgent_and_feedback(self):
        rows = replay(options(dict(meeting=3, urgent=3, routine=4, feedback=5)))
        self.assertTrue(any("meeting" in e for e in rows[2]["events"]))
        self.assertTrue(any("Urgent" in e for e in rows[2]["events"]))
        self.assertTrue(all(b["start"] >= "19:00" for b in rows[2]["blocks"]))
        self.assertTrue(all(b["end"] <= "20:00" for b in rows[2]["blocks"]))
        self.assertIn("Urgent assignment", rows[2]["overdue"])
        self.assertEqual(rows[2]["blocks"][0]["end"], "19:30")
        self.assertEqual(rows[2]["blocks"][0]["title"], "Urgent assignment")
        self.assertIn("change", rows[3]["events"][0])
        self.assertEqual(rows[4]["feedback"]["vote"], -1)
        self.assertEqual(QUESTIONS[rows[4]["feedback"]["topic"]], rows[3]["next_question"])

    def test_comparison_and_frozen_estimates(self):
        result = simulate(dict(meeting=None, routine=None, urgent=None, feedback=None))
        for row, base in zip(result["days"], result["baseline"]):
            self.assertEqual(row["matches"], base["matches"])
            self.assertEqual(len(row["overdue"]), base["overdue"])
        self.assertIsNone(result["days"][0]["recommendation"])
        self.assertIsNotNone(result["days"][1]["recommendation"])
        self.assertGreater(result["days"][-1]["evaluated"], 0)
        self.assertEqual(result["days"][1]["suggestions"][0]["question"],
                         result["days"][1]["next_question"])
