import json
import unittest
from pathlib import Path
from unittest.mock import patch

import benchmark


class BenchmarkTests(unittest.TestCase):
    def test_reference(self):
        path = Path(__file__).parent / "evidence" / "benchmark-v1.json"
        with patch("storage.read_data", side_effect=AssertionError("personal state accessed")):
            self.assertEqual(benchmark.results(), json.loads(path.read_text(encoding="utf8")))

    def test_first_observation_is_training_only(self):
        self.assertEqual(benchmark.effort([90, 60])["recommended_mae"], 30)
        self.assertEqual(benchmark.queries(["revision", "plan"])["first_hits"], 0)

    def test_schedule_conserves_minutes(self):
        result = benchmark.schedule()
        self.assertEqual(result["input_order_total"], result["planner_total"])
        self.assertEqual(result["planner_urgent_shortfall"], 0)
