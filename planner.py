"""A local first draft of the course tracker and study planner agents."""

# Standard-library imports keep the planner portable and require no extra packages.
import argparse
import json
import re
from collections import Counter
from datetime import date, datetime, timedelta
from pathlib import Path


# Store plan data beside the script so the CLI works without a separate database.
DATA_FILE = Path("study_data.json")
# Match ISO dates and optionally include an hour and minute.
DATE_PATTERN = r"\d{4}-\d{2}-\d{2}(?:[ T]\d{2}:\d{2})?"


def read_data():
    """Load persisted planner data, or return an empty starter structure."""
    if DATA_FILE.exists():
        return json.loads(DATA_FILE.read_text(encoding="utf-8"))
    return {"tasks": [], "availability": [], "busy": [], "history": []}


def save_data(data):
    """Write the complete planner state as formatted JSON."""
    DATA_FILE.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


def parse_time(value):
    """Convert an ISO-style string into a datetime object."""
    return datetime.fromisoformat(value.replace(" ", "T"))


def course_tracker(notice):
    """Extract candidates from one-item-per-line notices for human review."""
    candidates = []
    for line in notice.splitlines():
        # Only assignment, quiz, and lecture lines contain scheduling candidates.
        kind = re.search(r"\b(assignment|quiz|lecture)\b", line, re.I)
        date = re.search(DATE_PATTERN, line)
        if not kind or not date:
            continue
        # Weight and duration are optional; defaults are applied after matching.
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
    """Review extracted notice items and append only the ones the user approves."""
    data = read_data()
    candidates = course_tracker(Path(path).read_text(encoding="utf-8"))
    for task in candidates:
        print(json.dumps(task, indent=2))
        if input("Add this item? [y/N] ").strip().lower() == "y":
            # IDs are assigned locally as the next integer after the current maximum.
            task["id"] = max((item["id"] for item in data["tasks"]), default=0) + 1
            task["remaining_minutes"] = task["estimated_minutes"]
            data["tasks"].append(task)
    save_data(data)
    print(f"Reviewed {len(candidates)} candidate items.")


def overlaps(start, end, busy):
    """Check whether a proposed half-hour block intersects any busy interval."""
    return any(start < parse_time(item["end"]) and end > parse_time(item["start"]) for item in busy)


def pending_tasks(data):
    """Copy unfinished assignments and quizzes, excluding lectures and completed work."""
    return [dict(task) for task in data["tasks"]
            if task["kind"] != "lecture" and task["remaining_minutes"] > 0]


def priority_agent(tasks, slots):
    """Rank approved work and explain its deadline pressure in minutes."""
    ranked = []
    for task in tasks:
        deadline = parse_time(task["due"])
        # Capacity is estimated by counting available 30-minute blocks before the deadline.
        capacity = sum(30 for _, end in slots if end <= deadline)
        slack = capacity - task["remaining_minutes"]
        # Percentage weights influence ranking, while raw "marks" need a grading scheme first.
        weight = task["weight"] if task["weight_unit"] == "%" else 0
        reason = f"{capacity} free minutes before deadline, {task['remaining_minutes']} needed"
        if weight:
            reason += f", {weight:g}% of course grade"
        # Lower slack ranks first; weight and deadline resolve ties.
        ranked.append(((slack, -weight, deadline), task, reason))
    return [(task, reason) for _, task, reason in sorted(ranked, key=lambda item: item[0])]


def available_slots(data):
    """Create 30-minute free blocks, excluding busy periods and scheduled lectures."""
    busy = list(data["busy"])
    # Lectures occupy time only when they are not cancelled.
    busy.extend({"start": task["due"], "end": (parse_time(task["due"]) + timedelta(minutes=task["estimated_minutes"])).isoformat(timespec="minutes")}
                for task in data["tasks"] if task["kind"] == "lecture" and task.get("lecture_status") != "cancelled")
    slots = []
    for window in data["availability"]:
        cursor, end = parse_time(window["start"]), parse_time(window["end"])
        # Split each availability window into 30-minute candidate blocks.
        while cursor + timedelta(minutes=30) <= end:
            finish = cursor + timedelta(minutes=30)
            if not overlaps(cursor, finish, busy):
                slots.append((cursor, finish))
            cursor = finish
    # Merge adjacent blocks from separate availability records.
    free = []
    for start, end in sorted(set(slots)):
        if not free or start >= free[-1][1]:
            free.append((start, end))
    return free


def scheduling_agent(tasks, slots):
    """Fill available blocks in priority order and report work that cannot fit."""
    plan = []
    for index, (start, end) in enumerate(slots):
        # A task can only use a block that ends before its deadline.
        eligible = [task for task in tasks
                    if parse_time(task["due"]) >= end and task["remaining_minutes"] > 0]
        if not eligible:
            continue
        # Recalculate priorities for the remaining capacity in this section of the week.
        task, reason = priority_agent(eligible, slots[index:])[0]
        minutes = min(30, task["remaining_minutes"])
        task["remaining_minutes"] -= minutes
        # Preserve the block end based on actual minutes if less than 30 remain.
        plan.append({"start": start.isoformat(timespec="minutes"), "end": (start + timedelta(minutes=minutes)).isoformat(timespec="minutes"), "task_id": task["id"], "title": task["title"], "reason": reason})
    return plan, [task for task in tasks if task["remaining_minutes"] > 0]


def study_planner(data):
    """Prepare an independent list of pending work, then build the schedule."""
    return scheduling_agent(pending_tasks(data), available_slots(data))


def show_priorities():
    """Display pending work in ranked order with the reasoning for each rank."""
    data = read_data()
    ranked = priority_agent(pending_tasks(data), available_slots(data))
    if not ranked:
        print("No pending assignments or quizzes. Add one with: python planner.py import-notice <file>")
    for position, (task, reason) in enumerate(ranked, 1):
        print(f"{position}. {task['title']} (#{task['id']}) - {reason}")


def show_plan():
    """Print scheduled blocks and highlight any deadline shortfalls."""
    plan, unfinished = study_planner(read_data())
    for block in plan:
        print(f'{block["start"]}–{block["end"][11:]}  {block["title"]} (#{block["task_id"]})')
    for task in unfinished:
        print(f'SHORTFALL: {task["title"]} needs {task["remaining_minutes"]} more minutes before {task["due"]}')


def add_window(kind, start, end):
    """Validate and append an availability or busy interval."""
    start_time, end_time = parse_time(start), parse_time(end)
    if end_time <= start_time:
        raise ValueError("End must be after start")
    data = read_data()
    data[kind].append({"start": start_time.isoformat(timespec="minutes"), "end": end_time.isoformat(timespec="minutes")})
    save_data(data)


def log_work(task_id, minutes):
    """Subtract logged study time and update the estimate from comparable history."""
    if minutes <= 0:
        raise ValueError("Minutes must be positive")
    data = read_data()
    task = next((item for item in data["tasks"] if item["id"] == task_id), None)
    if task is None:
        raise ValueError(f"Unknown task #{task_id}")
    task["remaining_minutes"] = max(0, task["remaining_minutes"] - minutes)
    data["history"].append({"kind": task["kind"], "estimated_minutes": task["estimated_minutes"], "actual_minutes": minutes})
    # Suggest an estimate using the mean of actual time for the same task kind.
    comparable = [item["actual_minutes"] for item in data["history"] if item["kind"] == task["kind"]]
    print(f"Suggested estimate for a future {task['kind']}: {round(sum(comparable) / len(comparable))} minutes, based on {len(comparable)} logged session(s).")
    save_data(data)


def weekly_lectures(day):
    """Print lecture outcomes and professor details for a Monday-to-Sunday week."""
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
    """Validate lecture details and persist the outcome for a known lecture."""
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
    """Parse command-line arguments and route them to the appropriate operation."""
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
