import unittest
from datetime import datetime
from unittest.mock import patch

import dashboard
import demo
import storage


class DemoTests(unittest.TestCase):
    def test_sample(self):
        now = datetime(2026, 12, 31, 23, 59)
        view = dashboard.snapshot(demo.sample(now), now)
        self.assertTrue(view["demo"])
        self.assertEqual(sum(t["missing"] for t in view["tasks"]), 45)
        self.assertTrue(view["forecasts"])

    def test_isolation(self):
        original = storage.DATA_FILE
        def inspect(port):
            self.assertTrue(storage.read_data()["demo"])
            self.assertNotEqual(original, storage.DATA_FILE)
            self.file = storage.DATA_FILE
        with patch.object(dashboard, "serve", inspect):
            demo.run(8766)
        self.assertFalse(self.file.exists())
        self.assertEqual(storage.DATA_FILE, original)
