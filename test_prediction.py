import unittest
from copy import deepcopy
from datetime import datetime, timedelta

import behaviour
import prediction


class PredictionTests(unittest.TestCase):
    now = datetime(2026, 12, 31, 20)

    def data(self, topics):
        data = dict(tasks=[], availability=[], busy=[], history=[], interactions=[], forecasts=[])
        for i, topic in enumerate(reversed(topics)):
            behaviour.remember(data, topic, self.now - timedelta(days=i))
        return data

    def test_routine_shift_and_recency(self):
        data = self.data(["plan"]*14 + ["revision"]*7)
        ranked, _, info = behaviour.forecast_details(data, self.now)
        self.assertTrue(info["routine_changed"])
        self.assertEqual(ranked[0][1], "revision")
        self.assertEqual(info["confidence"], "high")
        self.assertFalse(info["fallback"])

    def test_sparse_falls_back_and_future_is_ignored(self):
        data = self.data(["plan"])
        before = behaviour.forecast_details(data, self.now)
        behaviour.remember(data, "revision", self.now + timedelta(days=1))
        after = behaviour.forecast_details(data, self.now)
        self.assertEqual(before, after)
        self.assertEqual(after[2]["confidence"], "low")
        self.assertTrue(after[2]["fallback"])
        self.assertEqual(after[0], behaviour.legacy_forecast(data, self.now)[0])

    def test_paired_fallback_and_recovery(self):
        data = self.data(["revision"]*10)
        for i in range(5):
            day = (self.now - timedelta(days=i+1)).date().isoformat()
            data["forecasts"].append(dict(day=day, topics=["plan"], candidate_topics=["plan"],
                                          baseline_topics=["revision"]))
        ranked, _, info = behaviour.forecast_details(data, self.now)
        self.assertTrue(info["fallback"])
        self.assertIn("exceeded baseline", info["reason"])
        self.assertEqual(info["compared"], 5)
        self.assertEqual(ranked, behaviour.legacy_forecast(data, self.now)[0])
        for record in data["forecasts"]:
            record["candidate_topics"] = ["revision"]
            record["baseline_topics"] = ["plan"]
        self.assertFalse(behaviour.forecast_details(data, self.now)[2]["fallback"])

    def test_first_forecast_and_baselines_stay_frozen(self):
        from contextlib import redirect_stdout
        import io
        data = self.data(["plan"]*5)
        with redirect_stdout(io.StringIO()):
            behaviour.predict_tomorrow(data, self.now)
            first = deepcopy(data["forecasts"][0])
            behaviour.remember(data, "revision", self.now)
            behaviour.predict_tomorrow(data, self.now)
        record = data["forecasts"][0]
        for field in ("topics", "candidate_topics", "baseline_topics"):
            self.assertEqual(record[field], first[field])
        self.assertEqual(len(data["forecasts"]), 1)

    def test_sparse_days_do_not_trigger_shift(self):
        days = {self.now.date()-timedelta(days=i): {"plan" if i > 3 else "revision"}
                for i in range(12)}
        self.assertFalse(prediction.changed_routine(days, self.now.date(), behaviour.QUESTIONS))

    def test_weekday_shift_with_same_topic_mix(self):
        week = ["plan", "lectures", "deadlines", "revision", "progress", "plan", "lectures"]
        data = self.data(week*2 + (week[2:] + week[:2]))
        days = prediction.observations(data, self.now, behaviour.QUESTIONS)
        self.assertTrue(prediction.changed_routine(days, self.now.date(), behaviour.QUESTIONS))

    def test_benchmark_reference(self):
        import json
        from pathlib import Path
        import prediction_benchmark
        reference = Path(__file__).parent / "evidence" / "prediction-benchmark-v2.json"
        self.assertEqual(prediction_benchmark.results(), json.loads(reference.read_text(encoding="utf8")))
        sparse = prediction_benchmark.results()["scenarios"]["sparse"]
        self.assertLess(sparse["paired"], sparse["observed"])
