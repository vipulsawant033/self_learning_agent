"""Disposable study history for the local demonstration server."""
from datetime import datetime, timedelta
from pathlib import Path
from tempfile import TemporaryDirectory

import storage
from learning import predict


def sample(now):
    data = dict(display_name="Alex", demo=True, tasks=[], availability=[], busy=[],
                history=[], interactions=[], forecasts=[], next_interaction=31)

    def stamp(offset, hour):
        return (now + timedelta(days=offset)).replace(hour=hour, minute=0).isoformat(timespec="minutes")

    def add(title, subject, kind, due, minutes):
        item = dict(id=len(data["tasks"])+1, title=title, subject=subject, kind=kind,
                    due=due, estimated_minutes=minutes, remaining_minutes=minutes,
                    weight=None, weight_unit=None)
        guess = predict(data, item)
        if guess:
            item.update(original_minutes=minutes, prediction=guess)
        data["tasks"].append(item)
        return item

    for i in range(30):
        day = i - 30
        topic = ("plan", "lectures", "deadlines", "plan", "revision")[i % 5]
        data["interactions"].append(dict(id=i+1, time=stamp(day, 8), topic=topic))
        data["forecasts"].append(dict(day=stamp(day, 8)[:10], topics=["plan", "lectures"], votes={}))
        if i % 3 != 2:
            task = add(f"Practice set {i+1}", "Statistics", "assignment", stamp(day, 21), 60)
            logged = stamp(day, 22 if i % 7 == 0 else 19)
            task.update(remaining_minutes=0, completed_at=logged)
            data["history"].append(dict(task_id=task["id"], kind="assignment", logged_at=logged,
                                        estimated_minutes=60, actual_minutes=(70, 85, 90, 75)[i % 4]))
    add("Probability quiz", "Statistics", "quiz", stamp(1, 18), 45)
    add("Regression project", "Machine learning", "assignment", stamp(2, 22), 240)
    add("Decision trees", "Machine learning", "lecture", stamp(1, 11), 60)
    for day in (1, 2):
        data["availability"].append(dict(start=stamp(day, 9), end=stamp(day, 12)))
    data["busy"].append(dict(start=stamp(1, 10), end=stamp(1, 11)))
    return data


def run(port):
    import dashboard
    import briefing
    original = storage.DATA_FILE
    with TemporaryDirectory() as folder:
        try:
            storage.DATA_FILE = Path(folder) / "study_data.json"
            storage.save_data(sample(datetime.now()))
            briefing.prepare()
            dashboard.serve(port)
        finally:
            storage.DATA_FILE = original
