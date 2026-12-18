"""Build a read-only snapshot for the local dashboard."""
from datetime import datetime, timedelta

from behaviour import forecast
from scheduling import study_planner


def snapshot(data, now=None):
    now = now or datetime.now()
    plan, left = study_planner(data, now)
    missing = {t["id"]: t["remaining_minutes"] for t in left}
    tasks, events = [], []
    for task in sorted(data["tasks"], key=lambda t: t["due"]):
        title = task["title"]
        if task["kind"] == "lecture":
            if task.get("lecture_status") != "cancelled":
                end = datetime.fromisoformat(task["due"]) + timedelta(minutes=task["estimated_minutes"])
                events.append(dict(start=task["due"], end=end.isoformat(timespec="minutes"),
                                   title=title, kind="lecture", id=task["id"]))
            continue
        tasks.append(dict(id=task["id"], title=title, kind=task["kind"], due=task["due"],
                          subject=task.get("subject", ""), remaining=task["remaining_minutes"],
                          missing=missing.get(task["id"], 0)))
    for block in plan:
        if (events and events[-1]["id"] == block["task_id"]
                and events[-1]["end"] == block["start"]):
            events[-1]["end"] = block["end"]
        else:
            events.append(dict(start=block["start"], end=block["end"], title=block["title"],
                               id=block["task_id"], kind="study"))
    for key in ("busy", "calendar_busy"):
        for window in data.get(key, []):
            events.append(dict(start=window["start"], end=window["end"], kind="busy", title="Busy"))
    ranked, details = forecast(data, now)
    return dict(now=now.isoformat(timespec="minutes"), name=data.get("display_name", ""),
                tasks=tasks, events=sorted(events, key=lambda e: e["start"]),
                forecasts=[dict(topic=t, reason=r, lines=details[t]) for _, t, r in ranked],
                availability=data["availability"])
