import unittest
from copy import deepcopy
from datetime import datetime
from dashboard import snapshot


class DashboardTests(unittest.TestCase):
    def setUp(self):
        self.now = datetime(2026, 12, 31, 15)
        self.data = dict(tasks=[], busy=[], availability=[], history=[])

    def test_empty(self):
        self.assertEqual(snapshot(self.data, self.now)["forecasts"], [])

    def test_snapshot(self):
        self.data["availability"].append(dict(start="2026-12-31T16:00", end="2026-12-31T17:00"))
        self.data["tasks"] = [
            dict(id=1, title="AI", kind="quiz", remaining_minutes=80,
                 due="2027-01-01T12:00", weight_unit=None),
            dict(id=2, title="ML", kind="lecture", due="2027-01-01T09:00", estimated_minutes=60),
            dict(id=3, title="X", kind="lecture", lecture_status="cancelled",
                 due="2027-01-01T09:00", estimated_minutes=60)]
        original = deepcopy(self.data)
        view = snapshot(self.data, self.now)
        self.assertEqual(self.data, original)
        self.assertEqual([e["kind"] for e in view["events"]], ["study", "lecture"])
        self.assertEqual(view["tasks"][0]["missing"], 20)
        self.assertIn("lectures", [f["topic"] for f in view["forecasts"]])
