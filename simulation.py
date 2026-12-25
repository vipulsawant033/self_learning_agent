"""Replay a fixed synthetic study month through the planner's learning rules."""
from datetime import datetime, timedelta

from behaviour import QUESTIONS, forecast_details, remember
from learning import predict
from scheduling import study_planner

START = datetime(2026, 1, 5)
DEFAULTS = dict(meeting=8, routine=15, urgent=12, feedback=19, vote=-1)
TOPICS = ("plan", "lectures", "deadlines", "plan", "revision", "progress", "revision")


def options(values):
    if not isinstance(values, dict) or set(values) - DEFAULTS.keys():
        raise ValueError("Choose valid simulation settings.")
    result = DEFAULTS | values
    for key in ("meeting", "routine", "urgent", "feedback"):
        day = result[key]
        if day is not None and (type(day) is not int or not (2 if key == "feedback" else 1) <= day <= 30):
            raise ValueError("Choose a day within the simulation.")
    if type(result["vote"]) is not int or result["vote"] not in (-1, 1):
        raise ValueError("Choose helpful or unhelpful feedback.")
    return result


def replay(settings):
    """Create predictions before observing outcomes. All state exists only in memory."""
    data = dict(tasks=[], availability=[], busy=[], history=[], interactions=[], forecasts=[])
    actual_left = {}
    rows, errors = [], []
    matches = 0

    def add(title, kind, due, minutes, actual):
        task = dict(id=len(data["tasks"])+1, title=title, subject="Statistics",
                    kind=kind, due=due.isoformat(timespec="minutes"), estimated_minutes=minutes,
                    remaining_minutes=minutes, weight=None, weight_unit=None)
        guess = predict(data, task)
        if guess:
            task.update(original_minutes=minutes, prediction=guess, remaining_minutes=guess["minutes"])
        data["tasks"].append(task)
        actual_left[task["id"]] = actual
        return task

    for index in range(30):
        day = index + 1
        date = START + timedelta(days=index)
        stamp = lambda hour, minute=0: date.replace(hour=hour, minute=minute)
        changed = settings["routine"] is not None and day >= settings["routine"]
        topic = TOPICS[(index + (3 if changed else 0)) % 7]
        previous = next((f for f in data["forecasts"] if f["day"] == date.date().isoformat()), None)
        first = previous["topics"][0] if previous else None
        if first == topic:
            matches += 1
        remember(data, topic, stamp(9))
        feedback = None
        if day == settings["feedback"] and previous:
            previous["votes"][first] = settings["vote"]
            feedback = dict(topic=first, vote=settings["vote"])
        data["availability"].append(dict(start=stamp(18).isoformat(timespec="minutes"),
                                         end=stamp(20).isoformat(timespec="minutes")))
        events = []
        if day == settings["meeting"]:
            data["busy"].append(dict(start=stamp(18).isoformat(timespec="minutes"),
                                    end=stamp(19).isoformat(timespec="minutes")))
            events.append("Unexpected meeting · 18:00–19:00")
        if day == settings["routine"]:
            events.append("Study questions change from this day onward")
        task = add(f"Statistics practice {day}", "assignment", stamp(20)+timedelta(days=1),
                   60, (75 if not changed else 90) + (index % 3)*5)
        if day == settings["urgent"]:
            add("Urgent assignment", "assignment", stamp(19, 30), 45, 45)
            events.append("Urgent assignment · due 19:30")
        blocks = []
        cursor = stamp(18)
        while cursor < stamp(20):
            plan, _ = study_planner(data, cursor)
            if not plan:
                break
            block = plan[0]
            start, end = (datetime.fromisoformat(block[k]) for k in ("start", "end"))
            current = next(t for t in data["tasks"] if t["id"] == block["task_id"])
            minutes = min((end-start)//timedelta(minutes=1), actual_left[current["id"]])
            actual_left[current["id"]] -= minutes
            current["remaining_minutes"] = (max(1, current["remaining_minutes"]-minutes)
                                             if actual_left[current["id"]] else 0)
            finish = start + timedelta(minutes=minutes)
            data["history"].append(dict(task_id=current["id"], actual_minutes=minutes,
                                        logged_at=finish.isoformat(timespec="minutes")))
            blocks.append(dict(title=current["title"], start=start.strftime("%H:%M"),
                               end=finish.strftime("%H:%M")))
            if not current["remaining_minutes"] and current.get("prediction"):
                actual = sum(h["actual_minutes"] for h in data["history"] if h["task_id"] == current["id"])
                errors.append((abs(current["original_minutes"]-actual),
                               abs(current["prediction"]["minutes"]-actual)))
            cursor = finish
        ranked, _, info = forecast_details(data, stamp(20))
        tomorrow = (date+timedelta(days=1)).date().isoformat()
        if ranked:
            data["forecasts"].append(dict(day=tomorrow, topics=[t for _, t, _ in ranked], votes={},
                                         candidate_topics=info["candidate_topics"],
                                         baseline_topics=info["baseline_topics"]))
        overdue = [t["title"] for t in data["tasks"] if t["remaining_minutes"] and
                   datetime.fromisoformat(t["due"]) <= stamp(20)]
        rows.append(dict(day=day, date=date.date().isoformat(), events=events, blocks=blocks,
                         topic=QUESTIONS[topic], predicted=QUESTIONS.get(first),
                         matched=first == topic if first else None, matches=matches, observed=day-1,
                         next_question=QUESTIONS[ranked[0][1]] if ranked else None,
                         suggestions=[dict(question=QUESTIONS[t], reason=r) for _, t, r in ranked],
                         confidence=info["confidence"], routine_changed=info["routine_changed"],
                         fallback=info["fallback"],
                         estimate=task["estimated_minutes"],
                         recommendation=task.get("prediction", {}).get("minutes"),
                         evaluated=len(errors), error=[round(sum(e[i] for e in errors)/len(errors), 1)
                                                       for i in (0, 1)] if errors else [],
                         overdue=overdue, feedback=feedback))
    return rows


def simulate(values):
    settings = options(values)
    baseline = replay(dict(meeting=None, routine=None, urgent=None, feedback=None, vote=-1))
    scenario = replay(settings)
    return dict(settings=settings, days=scenario,
                baseline=[dict(matches=r["matches"], observed=r["observed"], overdue=len(r["overdue"]))
                          for r in baseline])
