"""Record planner suggestions and explicit feedback in local study data."""
from datetime import datetime, timedelta

RATINGS = ("helpful", "incorrect")
CONTROLS = ("reschedule", "skip", "restore")


def policy(data, now):
    """Return active task deferrals and recent ratings for similar work."""
    controls, ratings = {}, {}
    for event in data.get("decisions", []):
        when = datetime.fromisoformat(event["time"])
        if when > now:
            continue
        if event["action"] in CONTROLS:
            controls[event["task_id"]] = event
        elif event["action"] in RATINGS and (now.date()-when.date()).days < 14:
            ratings[event["task_id"], when.date()] = event
    deferred = {task: event["until"] for task, event in controls.items()
                if event["action"] != "restore" and datetime.fromisoformat(event["until"]) > now}
    return deferred, list(ratings.values())


def preference(task, ratings):
    subject = task.get("subject", "").casefold()
    matching = [e for e in ratings if e["kind"] == task["kind"] and
                (not subject or e.get("subject", "").casefold() == subject)]
    score = max(-3, min(3, sum(1 if e["action"] == "helpful" else -1 for e in matching)))
    return score, len(matching)


def append(data, task, action, now, block=None, until=None):
    events = data.setdefault("decisions", [])
    event = dict(id=max((e["id"] for e in events), default=0)+1,
                 task_id=task["id"], title=task["title"], kind=task["kind"],
                 subject=task.get("subject", ""), due=task["due"],
                 time=now.isoformat(timespec="microseconds"), action=action)
    if block:
        event["block"] = {key: block[key] for key in ("start", "end", "reason")}
    if until:
        event["until"] = until
    events.append(event)
    return event


def save_plan(data, now):
    from scheduling import study_planner
    plan, _ = study_planner(data, now)
    tasks = {t["id"]: t for t in data["tasks"]}
    seen = set()
    for block in plan:
        task_id = block["task_id"]
        if task_id in seen:
            continue
        seen.add(task_id)
        # Avoid duplicate snapshots when saving the same suggestion again.
        if any(e["action"] == "proposed" and e["task_id"] == task_id and
               e["time"][:10] == now.date().isoformat() and
               e.get("block") == {k: block[k] for k in ("start", "end", "reason")}
               for e in data.get("decisions", [])):
            continue
        append(data, tasks[task_id], "proposed", now, block)


def record(data, task_id, action, now, until=None):
    from scheduling import parse_time, study_planner
    if action not in RATINGS + CONTROLS:
        raise ValueError("Choose helpful, incorrect, reschedule, skip or restore.")
    task = next((t for t in data["tasks"] if t["id"] == task_id and
                 t["kind"] != "lecture" and t["remaining_minutes"] > 0), None)
    if not task:
        raise ValueError("Choose a pending study task.")
    if action == "reschedule":
        if not isinstance(until, str):
            raise ValueError("Choose a time after now and before the deadline.")
        target = parse_time(until)
        if not now < target < parse_time(task["due"]):
            raise ValueError("Choose a time after now and before the deadline.")
        until = target.isoformat(timespec="minutes")
    elif action == "skip":
        until = (now.replace(hour=0, minute=0, second=0, microsecond=0)
                 + timedelta(days=1)).isoformat(timespec="minutes")
    else:
        until = None
    plan, _ = study_planner(data, now)
    block = next((b for b in plan if b["task_id"] == task_id), None)
    if action in RATINGS and not block:
        raise ValueError("Rate a task with a scheduled study block.")
    return append(data, task, action, now, block, until)


def history(data):
    """Describe later logged work without attributing it to a decision."""
    rows = []
    for event in reversed(data.get("decisions", [])):
        when = datetime.fromisoformat(event["time"])
        logs = [h for h in data["history"] if h.get("task_id") == event["task_id"]
                and h.get("logged_at") and datetime.fromisoformat(h["logged_at"]) > when]
        task = next((t for t in data["tasks"] if t["id"] == event["task_id"]), {})
        finished = task.get("completed_at")
        rows.append(dict(event, later_minutes=sum(h["actual_minutes"] for h in logs),
                         completed_later=bool(finished and datetime.fromisoformat(finished) > when)))
    return rows


def report(data, limit=20):
    rows = history(data)
    counts = {action: sum(r["action"] == action for r in rows) for action in RATINGS + CONTROLS}
    first_ratings = {}
    for row in reversed(rows):
        if row["action"] in RATINGS:
            first_ratings.setdefault(row["task_id"], row)
    return dict(counts=counts, rated_tasks=len(first_ratings),
                worked=sum(r["later_minutes"] > 0 for r in first_ratings.values()),
                finished=sum(r["completed_later"] for r in first_ratings.values()),
                minutes=sum(r["later_minutes"] for r in first_ratings.values()),
                rows=rows if limit is None else rows[:limit], total=len(rows))
