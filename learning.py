"""Learn effort corrections from completed work, with no external services."""
from collections import Counter
from statistics import mean


def completed(data):
    totals = Counter()
    for session in data["history"]:
        if "task_id" in session:
            totals[session["task_id"]] += session["actual_minutes"]
    for task in data["tasks"]:
        if (task["kind"] != "lecture" and not task["remaining_minutes"]
                and not task.get("incomplete_history") and totals[task["id"]] > 0):
            yield task, totals[task["id"]]


def baseline(task):
    return task.get("original_minutes", task["estimated_minutes"])


def predict(data, task):
    """Scale the original estimate by historical actual / original effort."""
    if task["kind"] == "lecture":
        return None
    samples = [(t, actual) for t, actual in completed(data)
               if t["kind"] == task["kind"] and baseline(t) > 0]
    if not samples:
        return None
    subject = task.get("subject", "")
    matches = [(t, actual) for t, actual in samples
               if subject and t.get("subject", "").casefold() == subject.casefold()]
    group = matches or samples
    actual_total = sum(actual for _, actual in group)
    original_total = sum(baseline(t) for t, _ in group)
    return dict(minutes=max(1, round(baseline(task) * actual_total / original_total)),
                subject=subject if matches else "all subjects", count=len(group),
                actual_total=actual_total, original_total=original_total)


def accuracy(data, subject=None):
    errors = []
    for task, actual in completed(data):
        if subject and task.get("subject", "").casefold() != subject.casefold():
            continue
        if task.get("prediction"):
            errors.append((abs(task["original_minutes"] - actual),
                           abs(task["prediction"]["minutes"] - actual)))
    if not errors:
        return "No completed tasks with a saved prediction yet."
    original, predicted = map(mean, zip(*errors))
    return (f"Mean absolute error across {len(errors)} completed task(s)\n"
            f"Original {original:.1f} minutes | Predicted {predicted:.1f} minutes")
