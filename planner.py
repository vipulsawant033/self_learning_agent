"""A local first draft of the course tracker and study planner agents."""

import argparse
import json
import re
from collections import Counter
from datetime import date, datetime, timedelta
from pathlib import Path


DATA_FILE = Path("study_data.json")
DATE_PATTERN = r"\d{4}-\d{2}-\d{2}(?:[ T]\d{2}:\d{2})?"


def read_data():
    if DATA_FILE.exists():
        return json.loads(DATA_FILE.read_text(encoding="utf-8"))
    return {"tasks": [], "availability": [], "busy": [], "history": []}


def save_data(data):
    DATA_FILE.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


def parse_time(value):
    return datetime.fromisoformat(value.replace(" ", "T"))


def course_tracker(notice):
    """Extract candidates from one-item-per-line notices for human review."""
    candidates = []
    for line in notice.splitlines():
        kind = re.search(r"\b(assignment|quiz|lecture)\b", line, re.I)
        date = re.search(DATE_PATTERN, line)
        if not kind or not date:
            continue
        weight = re.search(r"(\d+(?:\.\d+)?)\s*(%|marks?\b)", line, re.I)
        duration = re.search(r"(\d+)\s*(?:min|minutes?)\b", line, re.I)
        candidates.append({
            "kind": kind.group(1).lower(),
            "title": line[:kind.start()].strip(" -:") or kind.group(1).title(),
            "due": parse_time(date.group()).isoformat(timespec="minutes"),
            "weight": float(weight.group(1)) if weight else None,
            "weight_unit": weight.group(2).lower() if weight else None,
            "estimated_minutes": int(duration.group(1)) if duration else 60,
            "source": line.strip(),
        })
    return candidates


def import_notice(path):
    data = read_data()
    candidates = course_tracker(Path(path).read_text(encoding="utf-8"))
    for task in candidates:
        print(json.dumps(task, indent=2))
        if input("Add this item? [y/N] ").strip().lower() == "y":
            task["id"] = max((item["id"] for item in data["tasks"]), default=0) + 1
            task["remaining_minutes"] = task["estimated_minutes"]
            data["tasks"].append(task)
    save_data(data)
    print(f"Reviewed {len(candidates)} candidate items.")


def overlaps(start, end, busy):
    return any(start < parse_time(item["end"]) and end > parse_time(item["start"]) for item in busy)


def pending_tasks(data):
    return [dict(task) for task in data["tasks"]
            if task["kind"] != "lecture" and task["remaining_minutes"] > 0]


def priority_agent(tasks, slots):
    """Rank approved work and explain its deadline pressure in minutes."""
    ranked = []
    for task in tasks:
        deadline = parse_time(task["due"])
        capacity = sum(30 for _, end in slots if end <= deadline)
        slack = capacity - task["remaining_minutes"]
        weight = task["weight"] if task["weight_unit"] == "%" else 0
        reason = f"{capacity} free minutes before deadline, {task['remaining_minutes']} needed"
        if weight:
            reason += f", {weight:g}% of course grade"
        ranked.append(((slack, -weight, deadline), task, reason))
    return [(task, reason) for _, task, reason in sorted(ranked, key=lambda item: item[0])]


def available_slots(data):
    busy = list(data["busy"])
    busy.extend({"start": task["due"], "end": (parse_time(task["due"]) + timedelta(minutes=task["estimated_minutes"])).isoformat(timespec="minutes")}
                for task in data["tasks"] if task["kind"] == "lecture" and task.get("lecture_status") != "cancelled")
    slots = []
    for window in data["availability"]:
        cursor, end = parse_time(window["start"]), parse_time(window["end"])
        while cursor + timedelta(minutes=30) <= end:
            finish = cursor + timedelta(minutes=30)
            if not overlaps(cursor, finish, busy):
                slots.append((cursor, finish))
            cursor = finish
    free = []
    for start, end in sorted(set(slots)):
        if not free or start >= free[-1][1]:
            free.append((start, end))
    return free


def scheduling_agent(tasks, slots):
    plan = []
    for index, (start, end) in enumerate(slots):
        eligible = [task for task in tasks
                    if parse_time(task["due"]) >= end and task["remaining_minutes"] > 0]
        if not eligible:
            continue
        task, reason = priority_agent(eligible, slots[index:])[0]
        minutes = min(30, task["remaining_minutes"])
        task["remaining_minutes"] -= minutes
        plan.append({"start": start.isoformat(timespec="minutes"), "end": (start + timedelta(minutes=minutes)).isoformat(timespec="minutes"), "task_id": task["id"], "title": task["title"], "reason": reason})
    return plan, [task for task in tasks if task["remaining_minutes"] > 0]


def study_planner(data):
    return scheduling_agent(pending_tasks(data), available_slots(data))


def show_priorities():
    data = read_data()
    ranked = priority_agent(pending_tasks(data), available_slots(data))
    if not ranked:
        print("No pending assignments or quizzes. Add one with: python planner.py import-notice <file>")
    for position, (task, reason) in enumerate(ranked, 1):
        print(f"{position}. {task['title']} (#{task['id']}) - {reason}")


def show_plan():
    plan, unfinished = study_planner(read_data())
    for block in plan:
        print(f'{block["start"]}–{block["end"][11:]}  {block["title"]} (#{block["task_id"]})')
    for task in unfinished:
        print(f'SHORTFALL: {task["title"]} needs {task["remaining_minutes"]} more minutes before {task["due"]}')


def add_window(kind, start, end):
    start_time, end_time = parse_time(start), parse_time(end)
    if end_time <= start_time:
        raise ValueError("End must be after start")
    data = read_data()
    data[kind].append({"start": start_time.isoformat(timespec="minutes"), "end": end_time.isoformat(timespec="minutes")})
    save_data(data)


def log_work(task_id, minutes):
    if minutes <= 0:
        raise ValueError("Minutes must be positive")
    data = read_data()
    task = next((item for item in data["tasks"] if item["id"] == task_id), None)
    if task is None:
        raise ValueError(f"Unknown task #{task_id}")
    task["remaining_minutes"] = max(0, task["remaining_minutes"] - minutes)
    data["history"].append({"kind": task["kind"], "estimated_minutes": task["estimated_minutes"], "actual_minutes": minutes})
    comparable = [item["actual_minutes"] for item in data["history"] if item["kind"] == task["kind"]]
    print(f"Suggested estimate for a future {task['kind']}: {round(sum(comparable) / len(comparable))} minutes, based on {len(comparable)} logged session(s).")
    save_data(data)


def weekly_lectures(day):
    monday = day - timedelta(days=day.weekday())
    sunday = monday + timedelta(days=6)
    print(f"Lectures for {monday} through {sunday}")
    lectures = [task for task in read_data()["tasks"] if task["kind"] == "lecture"
                and monday <= parse_time(task["due"]).date() <= sunday]
    if not lectures:
        print("No lectures recorded for this week.")
        return
    counts = Counter(lecture.get("lecture_status", "unconfirmed") for lecture in lectures)
    print(f"{counts['held']} held | {counts['cancelled']} cancelled | {counts['unconfirmed']} unconfirmed")
    for lecture in sorted(lectures, key=lambda item: item["due"]):
        print(f"#{lecture['id']} {lecture['due']}  {lecture['title']} | "
              f"{lecture.get('professor', 'Professor unknown')} | "
              f"{lecture.get('lecture_status', 'unconfirmed')}")


def record_lecture(task_id, professor, status):
    data = read_data()
    lecture = next((task for task in data["tasks"]
                    if task["id"] == task_id and task["kind"] == "lecture"), None)
    if lecture is None:
        raise ValueError(f"No lecture with ID {task_id}")
    if not professor.strip():
        raise ValueError("Enter the professor's name")
    if status == "held" and parse_time(lecture["due"]) > datetime.now():
        raise ValueError("This lecture is scheduled for the future")
    lecture.update(professor=professor.strip(), lecture_status=status)
    save_data(data)
    print(f"Recorded {lecture['title']} as {status} with {lecture['professor']}.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    notice = commands.add_parser("import-notice")
    notice.add_argument("file")
    for name in ("available", "busy"):
        command = commands.add_parser(name)
        command.add_argument("start", help="YYYY-MM-DDTHH:MM")
        command.add_argument("end", help="YYYY-MM-DDTHH:MM")
    commands.add_parser("priorities")
    commands.add_parser("plan")
    lectures = commands.add_parser("lectures", help="Show this week's lectures and professors")
    lectures.add_argument("--week-of", type=date.fromisoformat, default=date.today())
    record = commands.add_parser("record-lecture", help="Record who taught a scheduled lecture and its outcome")
    record.add_argument("task_id", type=int)
    record.add_argument("status", choices=["held", "cancelled", "unconfirmed"])
    record.add_argument("--professor", required=True)
    work = commands.add_parser("log-work")
    work.add_argument("task_id", type=int)
    work.add_argument("minutes", type=int)
    args = parser.parse_args()
    if args.command == "import-notice":
        import_notice(args.file)
    elif args.command in ("available", "busy"):
        add_window("availability" if args.command == "available" else "busy", args.start, args.end)
    elif args.command == "priorities":
        show_priorities()
    elif args.command == "lectures":
        weekly_lectures(args.week_of)
    elif args.command == "record-lecture":
        try:
            record_lecture(args.task_id, args.professor, args.status)
        except ValueError as error:
            parser.error(str(error))
    elif args.command == "plan":
        show_plan()
    else:
        log_work(args.task_id, args.minutes)


if __name__ == "__main__":
    main()
