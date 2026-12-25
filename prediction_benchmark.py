"""Chronological, synthetic comparison of candidate and previous topic rankings."""
import json
import random
from datetime import datetime, timedelta

from behaviour import forecast_details, remember

WEEK = ("plan", "lectures", "deadlines", "plan", "revision", "progress", "revision")
START = datetime(2030, 1, 7, 20)


def sequences():
    rng = random.Random(16)
    noise = [rng.choice(WEEK) if rng.random() < 0.3 else WEEK[i % 7] for i in range(56)]
    return dict(weekly=list(WEEK)*8,
                changed=list(WEEK)*4 + list(reversed(WEEK))*4,
                noisy=noise,
                sparse=[WEEK[i % 7] if i % 3 == 0 else None for i in range(56)])


def evaluate(sequence):
    data = dict(tasks=[], availability=[], busy=[], history=[], interactions=[], forecasts=[])
    totals = dict(observed=0, paired=0, candidate_first=0, baseline_first=0,
                  selected_first=0, selected_any=0, fallbacks=0, shift_flags=0)
    for i, topic in enumerate(sequence):
        now = START + timedelta(days=i)
        yesterday = next((f for f in data["forecasts"] if f["day"] == now.date().isoformat()), None)
        if topic is not None:
            totals["observed"] += 1
            if yesterday and yesterday["candidate"] and yesterday["baseline"]:
                totals["paired"] += 1
                totals["candidate_first"] += yesterday["candidate"][0] == topic
                totals["baseline_first"] += yesterday["baseline"][0] == topic
                totals["selected_first"] += yesterday["selected"][0] == topic
                totals["selected_any"] += topic in yesterday["selected"]
                totals["fallbacks"] += yesterday["fallback"]
                totals["shift_flags"] += yesterday["shift"]
            remember(data, topic, now)
        ranked, _, info = forecast_details(data, now)
        if ranked:
            selected = [t for _, t, _ in ranked]
            data["forecasts"].append(dict(day=(now+timedelta(days=1)).date().isoformat(),
                topics=selected, candidate_topics=info["candidate_topics"],
                baseline_topics=info["baseline_topics"], votes={},
                candidate=info["candidate_topics"], baseline=info["baseline_topics"],
                selected=selected, fallback=info["fallback"], shift=info["routine_changed"]))
    return totals


def results():
    return dict(dataset="synthetic-topics-v2", scenarios={name: evaluate(seq)
                                                        for name, seq in sequences().items()})


if __name__ == "__main__":
    print(json.dumps(results(), indent=2, sort_keys=True))
