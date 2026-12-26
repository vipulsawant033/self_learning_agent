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
    metrics = []
    for task in tasks:
        due = parse_time(task["due"])
        capacity = sum(minutes(a, min(b, due)) for a, b in slots if a < due)
        metrics.append((task, due, capacity))
    cursor = slots[0][0] if slots else None
    protected = [due for task, due, capacity in metrics if cursor is not None and
                 (due <= cursor + timedelta(minutes=60) or capacity - task["remaining_minutes"] < 30)]
    for task, due, capacity in metrics:
        needed = task["remaining_minutes"]
        weight = task["weight"] if task["weight_unit"] == "%" else 0
        reason = f"due {task['due']}, {capacity} free minutes, {needed} needed"
        if weight:
            reason += f", {weight:g}% of course grade"
        priority_due = due
        score = task.get("_preference", 0)
        # Keep imminent deadlines and tasks with little spare capacity protected.
        if score and cursor is not None and due > cursor + timedelta(minutes=60) and capacity-needed >= 30:
            priority_due = due - timedelta(minutes=5*score)
            earlier = [deadline for deadline in protected if deadline < due]
            if earlier:
                priority_due = max(priority_due, max(earlier) + timedelta(minutes=1))
            reason += f", feedback priority {score:+d}"
        ranked.append(((priority_due, capacity - needed, -weight), task, reason))
    return [(t, r) for _, t, r in sorted(ranked, key=lambda row: row[0])]


def scheduling_agent(tasks, slots):
    plan = []
    for i, (cursor, end) in enumerate(slots):
        while cursor < end:
            eligible = [t for t in tasks if t["remaining_minutes"] > 0
                        and parse_time(t["due"]) > cursor
                        and (not t.get("_not_before") or parse_time(t["_not_before"]) <= cursor)]
            releases = [parse_time(t["_not_before"]) for t in tasks if t["remaining_minutes"] > 0
                        and t.get("_not_before") and cursor < parse_time(t["_not_before"]) < end
                        and parse_time(t["due"]) > parse_time(t["_not_before"])]
            if not eligible:
                if not releases:
                    break
                cursor = min(releases)
                continue
            task, reason = priority_agent(eligible, [(cursor, end)] + slots[i+1:])[0]
            limit = min(end, parse_time(task["due"]), *releases)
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
    import decisions
    now = now or datetime.now()
    deferred, ratings = decisions.policy(data, now)
    tasks = pending_tasks(data)
    for task in tasks:
        if task["id"] in deferred:
            task["_not_before"] = deferred[task["id"]]
        score, _ = decisions.preference(task, ratings)
        if score:
            task["_preference"] = score
    return scheduling_agent(tasks, available_slots(data, now))
