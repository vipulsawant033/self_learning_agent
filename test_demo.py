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

    def test_chat_upload(self):
        from web_chat import Chats
        from base64 import b64encode
        chats = Chats()
        file = dict(file="trees.md", content=b64encode(b"Entropy measures uncertainty.").decode())
        key = chats.respond(file)["session"]
        self.assertIn("trees.md L1", chats.respond(dict(session=key, question="Entropy"))["answer"])
        with self.assertRaises(ValueError):
            chats.respond(dict(file, file="../trees.md"))
        chats.respond(dict(session=key, clear=True))
        self.assertFalse(chats.sessions)

    def test_chart_excludes_undated_work(self):
        now = datetime(2027, 1, 1)
        data = demo.sample(now)
        data["history"].append(dict(actual_minutes=500))
        chart = dashboard.analytics(data, now)
        self.assertEqual(len(chart["days"]), 7)
        self.assertEqual(chart["days"]["2027-01-01"], 0)
        self.assertEqual(chart["count"], 19)
        self.assertEqual(len(chart["errors"]), 2)
