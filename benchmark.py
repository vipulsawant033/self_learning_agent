"""Deterministic, in-memory comparisons with no access to planner files."""
import json
from collections import Counter
from datetime import datetime, timedelta
from statistics import mean

from behaviour import legacy_forecast, remember
from learning import predict
from scheduling import study_planner

START = datetime(2030, 1, 7, 8)
TOPICS = ("plan", "lectures", "deadlines", "plan", "revision", "progress", "plan")


def empty():
    return dict(tasks=[], availability=[], busy=[], history=[])


def effort(actuals):
    data = empty()
    errors = []
    for i, actual in enumerate(actuals):
        task = dict(id=i+1, kind="assignment", subject="AI", estimated_minutes=60)
        guess = predict(data, task)
        if guess:
            errors.append((abs(60-actual), abs(guess["minutes"]-actual), guess["fallback"]))
            task.update(prediction=guess, original_minutes=60)
        task["remaining_minutes"] = 0
        data["tasks"].append(task)
        data["history"].append(dict(task_id=i+1, actual_minutes=actual))
    original, predicted, fallback = zip(*errors)
    return dict(tasks=len(errors), original_mae=round(mean(original), 2),
                recommended_mae=round(mean(predicted), 2), fallbacks=sum(fallback))


def queries(sequence):
    data = empty()
    counts = Counter()
    baseline = first = any_hit = 0
    for index, topic in enumerate(sequence):
        day = START + timedelta(days=index)
        if index:
            ranked, _ = legacy_forecast(data, day - timedelta(hours=12))
            topics = [t for _, t, _ in ranked]
            baseline += counts.most_common(1)[0][0] == topic
            first += bool(topics) and topics[0] == topic
            any_hit += topic in topics
            if topics:
                data.setdefault("forecasts", []).append(dict(day=day.date().isoformat(), topics=topics))
        remember(data, topic, day)
        counts[topic] += 1
    return dict(days=len(sequence)-1, frequency_hits=baseline, first_hits=first, any_hits=any_hit)


def schedule():
    # Both strategies get the same 90 minutes. Compare against input order.
    data = empty()
    for i, (due, minutes) in enumerate([(4, 240), (1, 45)]):
        data["tasks"].append(dict(id=i, title=str(i), kind="assignment", weight_unit=None,
                                  due=(START+timedelta(days=due)).isoformat(), remaining_minutes=minutes))
    data["availability"].append(dict(start=START.isoformat(), end=(START+timedelta(minutes=90)).isoformat()))
    _, left = study_planner(data, START)
    free = 90
    fifo = []
    for task in data["tasks"]:
        used = min(free, task["remaining_minutes"])
        free -= used
        fifo.append(task["remaining_minutes"]-used)
    return dict(input_order_urgent_shortfall=fifo[1],
                planner_urgent_shortfall=sum(t["remaining_minutes"] for t in left if t["id"] == 1),
                input_order_total=sum(fifo), planner_total=sum(t["remaining_minutes"] for t in left))


def results():
    return dict(dataset="synthetic-v1", schedule=schedule(),
                effort_consistent=effort([75, 80, 85, 80]*10),
                effort_shift=effort([90]*20 + [60]*20),
                query_weekly=queries(TOPICS*8),
                query_shift=queries(TOPICS*4 + TOPICS[::-1]*4))


if __name__ == "__main__":
    print(json.dumps(results(), indent=2, sort_keys=True))
