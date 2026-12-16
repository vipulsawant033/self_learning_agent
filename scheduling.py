from datetime import datetime, timedelta


def parse_time(value):
    result = datetime.fromisoformat(value.replace(" ", "T"))
    if result.tzinfo is not None or result.second or result.microsecond:
        raise ValueError("Use local time with minute precision (YYYY-MM-DDTHH:MM)")
    return result


def merged(windows):
    result = []
    for start, end in sorted(windows):
        if end <= start:
            raise ValueError("End must be after start")
        if result and start <= result[-1][1]:
            result[-1] = (result[-1][0], max(end, result[-1][1]))
        else:
            result.append((start, end))
    return result


def available_slots(data, now=None):
    """Subtract meetings and active lectures from future availability."""
    now = now or datetime.now()
    if now.second or now.microsecond:
        now = now.replace(second=0, microsecond=0) + timedelta(minutes=1)

    def windows(key):
        return [(parse_time(w["start"]), parse_time(w["end"])) for w in data.get(key, [])]

    busy = windows("busy") + windows("calendar_busy")
    for task in data["tasks"]:
        if task["kind"] == "lecture" and task.get("lecture_status") != "cancelled":
            start = parse_time(task["due"])
            busy.append((start, start + timedelta(minutes=task["estimated_minutes"])))
    busy = merged(busy)
    free = []
    for start, end in merged(windows("availability")):
        cursor = max(start, now)
        for a, b in busy:
            if a >= end or cursor >= end:
                break
            if cursor < a:
                free.append((cursor, a))
            cursor = max(cursor, b)
        if cursor < end:
            free.append((cursor, end))
    return free


def pending_tasks(data):
    return [dict(t) for t in data["tasks"]
            if t["kind"] != "lecture" and t["remaining_minutes"] > 0]


def minutes(start, end):
    return (end - start) // timedelta(minutes=1)


def priority_agent(tasks, slots):
    """Earliest deadline first protects near-term work when overloaded."""
    ranked = []
    for task in tasks:
        due = parse_time(task["due"])
        capacity = sum(minutes(a, min(b, due)) for a, b in slots if a < due)
        needed = task["remaining_minutes"]
        weight = task["weight"] if task["weight_unit"] == "%" else 0
        reason = f"due {task['due']}, {capacity} free minutes, {needed} needed"
        if weight:
            reason += f", {weight:g}% of course grade"
        ranked.append(((due, capacity - needed, -weight), task, reason))
    return [(t, r) for _, t, r in sorted(ranked, key=lambda row: row[0])]


def scheduling_agent(tasks, slots):
    plan = []
    for i, (cursor, end) in enumerate(slots):
        while cursor < end:
            eligible = [t for t in tasks if t["remaining_minutes"] > 0
                        and parse_time(t["due"]) > cursor]
            if not eligible:
                break
            task, reason = priority_agent(eligible, [(cursor, end)] + slots[i+1:])[0]
            limit = min(end, parse_time(task["due"]))
            duration = min(30, task["remaining_minutes"], minutes(cursor, limit))
            if duration <= 0:
                break
            finish = cursor + timedelta(minutes=duration)
            task["remaining_minutes"] -= duration
            plan.append(dict(start=cursor.isoformat(timespec="minutes"),
                             end=finish.isoformat(timespec="minutes"),
                             task_id=task["id"], title=task["title"], reason=reason))
            cursor = finish
    return plan, [t for t in tasks if t["remaining_minutes"] > 0]


def study_planner(data, now=None):
    return scheduling_agent(pending_tasks(data), available_slots(data, now))
