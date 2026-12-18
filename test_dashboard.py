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
