"""Outcome metrics computed from recorded facts and frozen predictions."""
from datetime import datetime
from scheduling import study_planner


def schedule_metrics(data, now):
    on_time = late = overdue = unknown = 0
    needed = 0
    for task in data["tasks"]:
        if task["kind"] == "lecture":
            continue
        due = datetime.fromisoformat(task["due"])
        if due > now:
            needed += task["remaining_minutes"]
        elif task["remaining_minutes"]:
            overdue += 1
        elif not task.get("completed_at"):
            unknown += 1
        elif datetime.fromisoformat(task["completed_at"]) <= due:
            on_time += 1
        else:
            late += 1
    plan, _ = study_planner(data, now)
    scheduled = sum((datetime.fromisoformat(b["end"]) - datetime.fromisoformat(b["start"]))
                    .total_seconds() // 60 for b in plan)
    return dict(on_time=on_time, late=late, overdue=overdue, unknown=unknown,
                assessed=on_time + late + overdue, needed=needed, scheduled=int(scheduled))
