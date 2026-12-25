import unittest
from copy import deepcopy
from datetime import datetime
from dashboard import snapshot


class DashboardTests(unittest.TestCase):
    def test_save_and_rate_forecast(self):
        import storage
        from dashboard import change
        from demo import sample
        from pathlib import Path
        from tempfile import TemporaryDirectory
        from unittest.mock import patch
        from datetime import timedelta
        with TemporaryDirectory() as folder, patch.object(storage, "DATA_FILE", Path(folder)/"data.json"):
            storage.save_data(sample(datetime.now()))
            change(dict(action="forecast"))
            data = storage.read_data()
            tomorrow = (datetime.now().date()+timedelta(days=1)).isoformat()
            first = next(f for f in data["forecasts"] if f["day"] == tomorrow)
            topic = first["latest"][0]
            change(dict(action="forecast-feedback", topic=topic, vote=1))
            change(dict(action="forecast"))
            updated = next(f for f in storage.read_data()["forecasts"] if f["day"] == tomorrow)
            for field in ("topics", "candidate_topics", "baseline_topics"):
                self.assertEqual(first[field], updated[field])
            self.assertEqual(updated["votes"][topic], 1)
            with self.assertRaises(ValueError):
                change(dict(action="forecast-feedback", topic=topic, vote=0))

    def setUp(self):
        self.now = datetime(2026, 12, 31, 15)
        self.data = dict(tasks=[], busy=[], availability=[], history=[])

    def test_empty(self):
        view = snapshot(self.data, self.now)
        self.assertEqual(view["forecasts"], [])
        self.assertIsNone(view["analytics"]["effort"])
        self.assertIsNone(view["analytics"]["questions"])

    def test_learning_windows_and_saved_reasons(self):
        from demo import sample
        data = sample(self.now)
        data["forecasts"].reverse()
        data["interactions"].pop()
        data["forecasts"].append(dict(day="2026-12-31", topics=["plan"]))
        data["interactions"].append(dict(time="2026-12-31T08:00", topic="plan"))
        original = deepcopy(data)
        view = snapshot(data, self.now)
        stats = view["analytics"]
        self.assertEqual((stats["observed"], stats["matches"]), (29, 12))
        self.assertEqual(stats["questions"], dict(size=7, first=[42.9], latest=[42.9]))
        self.assertEqual(stats["effort"]["size"], 7)
        self.assertIn("45 needed", view["tasks"][-2]["why"][0])
        self.assertIn("20 earlier assignment", view["tasks"][-1]["why"][-1])
        self.assertEqual(data, original)

    def test_effort_uses_final_log_order_and_original_minutes(self):
        from dashboard import analytics, explanation
        for i in (1, 2, 3):
            self.data["tasks"].append(dict(id=i, kind="quiz", remaining_minutes=0,
                original_minutes=30, estimated_minutes=45, prediction=dict(minutes=45)))
        self.data["history"] = [dict(task_id=i, actual_minutes=m)
                                for i, m in [(1, 20), (3, 45), (2, 40), (1, 10)]]
        stats = analytics(self.data, self.now)
        self.assertEqual(stats["effort"], dict(size=1, first=[15, 0], latest=[0, 15]))
        task = self.data["tasks"][0]
        task["prediction"] = dict(minutes=30, fallback=True)
        self.assertIn("Kept the original", explanation(task, None)[-1])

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

    def test_actions(self):
        import tempfile
        from pathlib import Path
        from unittest.mock import patch
        import storage
        from dashboard import change
        with tempfile.TemporaryDirectory() as tmp, patch.object(storage, "DATA_FILE", Path(tmp)/"data.json"):
            change(dict(action="name", name=" Lee "))
            change(dict(action="task", title="Quiz", kind="quiz", due="2099-01-03T12:00", minutes=60))
            change(dict(action="availability", start="2099-01-01T10:00", end="2099-01-01T11:00"))
            change(dict(action="log", id=1, minutes=20))
            view = snapshot(storage.read_data(), self.now)
            self.assertEqual(view["name"], "Lee")
            self.assertEqual(view["tasks"][0]["remaining"], 40)
            self.assertEqual(view["events"][0]["end"], "2099-01-01T10:40")
            with self.assertRaises(ValueError):
                change(dict(action="busy", start="2099-01-01T11:00", end="2099-01-01T10:00"))

    def test_local_server(self):
        import json
        import tempfile
        from http.client import HTTPConnection
        from http.server import ThreadingHTTPServer
        from pathlib import Path
        from threading import Thread
        from unittest.mock import patch
        import storage
        from dashboard import Handler
        tmp = self.enterContext(tempfile.TemporaryDirectory())
        self.enterContext(patch.object(storage, "DATA_FILE", Path(tmp)/"data.json"))
        server = self.enterContext(ThreadingHTTPServer(("127.0.0.1", 0), Handler))
        Thread(target=server.serve_forever, daemon=True).start()
        self.addCleanup(server.shutdown)
        client = HTTPConnection(*server.server_address, timeout=5)
        self.addCleanup(client.close)
        for path in ["/", "/app.js", "/style.css", "/hills.svg"]:
            client.request("GET", path)
            response = client.getresponse()
            self.assertEqual(response.status, 200)
            self.assertTrue(response.read())
        body = json.dumps({"action": "name", "name": "Lee"})
        headers = {"Content-Type": "application/json", "Origin": "https://example.com"}
        client.request("POST", "/api", body, headers)
        self.assertEqual(client.getresponse().status, 403)
        self.assertFalse(storage.DATA_FILE.exists())
        headers["Origin"] = f"http://127.0.0.1:{server.server_port}"
        client.request("POST", "/api", body, headers)
        self.assertEqual(client.getresponse().status, 200)
        client.request("GET", "/api")
        self.assertEqual(json.loads(client.getresponse().read())["name"], "Lee")
