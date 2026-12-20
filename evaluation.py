"""Outcome metrics computed from recorded facts and frozen predictions."""
from datetime import datetime
from statistics import mean

from behaviour import outcomes
from learning import baseline, completed
from scheduling import study_planner


def schedule_metrics(data, now, plan=None):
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
    if plan is None:
        plan, _ = study_planner(data, now)
    scheduled = sum((datetime.fromisoformat(b["end"]) - datetime.fromisoformat(b["start"]))
                    .total_seconds() // 60 for b in plan)
    return dict(on_time=on_time, late=late, overdue=overdue, unknown=unknown,
                assessed=on_time + late + overdue, needed=needed, scheduled=int(scheduled))


def report(data, now, plan=None):
    result = {}
    steps = []
    errors = [(abs(baseline(t) - actual), abs(t["prediction"]["minutes"] - actual),
               abs(t["prediction"].get("candidate", t["prediction"]["minutes"]) - actual),
               bool(t["prediction"].get("fallback")))
              for t, actual in completed(data) if t.get("prediction")]
    if errors:
        original, predicted, candidate, _ = map(mean, zip(*errors))
        result["Effort"] = (f"Mean absolute error on {len(errors)} tasks in minutes. "
                            f"Original {original:.1f}, predicted {predicted:.1f}, raw model {candidate:.1f}. "
                            f"Original retained after evaluation on {sum(e[3] for e in errors)} tasks.")
        if predicted > original:
            steps.append("Check estimates before accepting them. Original estimates have less error.")
    else:
        result["Effort"] = "No completed tasks with saved predictions yet."
    rows = list(outcomes(data, now.date()))
    past = sum(f["day"] < now.date().isoformat() for f in data.get("forecasts", []))
    if rows:
        first = sum(f["topics"][0] in seen for f, seen in rows)
        any_hit = sum(bool(seen.intersection(f["topics"])) for f, seen in rows)
        result["Questions"] = (f"First choice matched on {first}/{len(rows)} observed days. "
                               f"Any suggestion matched on {any_hit}/{len(rows)}. "
                               f"Excluded days without queries {past-len(rows)}.")
    else:
        result["Questions"] = "No finished forecast days with recorded questions yet."
        steps.append("Run 'tomorrow' and record next-day questions with 'ask'.")
    m = schedule_metrics(data, now, plan)
    result["Deadlines"] = (f"{m['on_time']}/{m['assessed']} on time." if m["assessed"]
                           else "No assessable deadlines yet.")
    result["Deadlines"] += (f" {m['late']} late, {m['overdue']} still overdue, "
                            f"{m['unknown']} undated completions excluded.")
    if m["overdue"]:
        steps.append("Review overdue work and log any unrecorded completions.")
    result["Schedule"] = (f"{m['scheduled']}/{m['needed']} minutes scheduled before future deadlines."
                          if m["needed"] else "No pending work with future deadlines.")
    if m["needed"] > m["scheduled"]:
        steps.append(f"Find {m['needed']-m['scheduled']} more minutes before the affected deadlines.")
    result["Next steps"] = " ".join(steps) or "Keep logging actual study time and questions."
    return result
