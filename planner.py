"""Plan study sessions and evaluate local effort predictions."""

import argparse
import behaviour
import calendar_io
import decisions
import json
from collections import Counter
from datetime import date, datetime, timedelta
from pathlib import Path

from learning import accuracy, predict
from notices import course_tracker
from scheduling import available_slots, parse_time, pending_tasks, priority_agent, study_planner
from storage import read_data, save_data as persist


def save_data(data):
    """Keep the local calendar current after each successful planner mutation."""
    persist(data)
    if "auto_reminder" in data:
        try:
            calendar_io.export(data, calendar_io.OUTPUT, data["auto_reminder"], replace=True)
        except (ValueError, OSError) as error:
            raise ValueError(f"Planner data saved, but calendar refresh failed. {error}") from error


def import_calendar(path):
    windows = calendar_io.read_busy(path)
    data = read_data()
    now = datetime.now()
    before, _ = study_planner(data, now)
    data["calendar_busy"] = windows
    after, left = study_planner(data, now)
    save_data(data)
    print(f"Replaced imported calendar with {len(windows)} busy intervals.")
    if before != after:
        print("Revised study plan")
        print_plan(after, [] if "auto_reminder" in data else left)


def import_notice(path):
    """Review extracted notice items and append only the ones the user approves."""
    data = read_data()
    candidates = course_tracker(Path(path).read_text(encoding="utf-8"))
    for task in candidates:
        prediction = predict(data, task)
        print(json.dumps(task, indent=2))
        prompt = "Add this item? [y/N] "
        if prediction:
            task["original_minutes"] = task["estimated_minutes"]
            task["prediction"] = prediction
            print(f"Suggested {prediction['minutes']} minutes from {prediction['count']} "
                  f"completed {task['kind']}(s) ({prediction['subject']}). "
                  f"Actual {prediction['actual_total']} vs original {prediction['original_total']} minutes.")
            if prediction["fallback"]:
                print(f"Keeping original duration. The model had more error over "
                      f"{prediction['compared']} recent tasks.")
            prompt = "Add with prediction [y], original [o], custom minutes [number] or skip [N]? "
        answer = input(prompt).strip().lower()
        if prediction and answer.isdecimal() and int(answer) > 0:
            task["estimated_minutes"] = int(answer)
        elif prediction and answer == "y":
            task["estimated_minutes"] = prediction["minutes"]
        elif answer != "y" and not (prediction and answer == "o"):
            continue

        # IDs are assigned locally as the next integer after the current maximum.
        task["id"] = max((item["id"] for item in data["tasks"]), default=0) + 1
        task["remaining_minutes"] = task["estimated_minutes"]
        data["tasks"].append(task)
    save_data(data)
    print(f"Reviewed {len(candidates)} candidate items.")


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
    print_plan(*study_planner(read_data()))


def print_plan(plan, unfinished):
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


def log_work(task_id, minutes, done=False, remaining=None):
    """Accumulate sessions and learn from completed tasks only."""
    if minutes <= 0:
        raise ValueError("Minutes must be positive")
    data = read_data()
    if remaining is not None and remaining < 0:
        raise ValueError("Remaining minutes cannot be negative")
    task = next((t for t in data["tasks"] if t["id"] == task_id
                 and t["kind"] != "lecture" and t["remaining_minutes"] > 0), None)
    if task is None:
        raise ValueError(f"No pending assignment or quiz with ID {task_id}")
    if task["remaining_minutes"] != task["estimated_minutes"] and not any(
        h.get("task_id") == task_id for h in data["history"]
    ):
        task["incomplete_history"] = True
    task["remaining_minutes"] = 0 if done else max(0, task["remaining_minutes"] - minutes)
    if remaining is not None:
        task["remaining_minutes"] = remaining
    logged_at = datetime.now().isoformat(timespec="microseconds")
    if not task["remaining_minutes"]:
        task["completed_at"] = logged_at
    data["history"].append(dict(task_id=task_id, kind=task["kind"], logged_at=logged_at,
                                estimated_minutes=task["estimated_minutes"], actual_minutes=minutes))
    save_data(data)
    estimate = predict(data, task)
    if estimate:
        print(f"Suggested estimate for a similar {task['kind']}: "
              f"{estimate['minutes']} minutes from {estimate['count']} completed task(s) "
              f"({estimate['subject']}).")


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
    version = Path(__file__).with_name("VERSION").read_text(encoding="ascii").strip()
    parser.add_argument("--version", action="version", version=f"Study Planner {version}")
    commands = parser.add_subparsers(dest="command", required=True)
    dashboard = commands.add_parser("dashboard", help="Serve the local study dashboard")
    dashboard.add_argument("--port", type=int, default=8765)
    dashboard.add_argument("--brief-at", help="Run the briefing worker alongside the dashboard (HH:MM)")
    worker = commands.add_parser("briefing-worker", help="Keep daily briefings ready locally")
    worker.add_argument("--at", default="21:00", help="Local preparation time HH:MM")
    worker.add_argument("--once", action="store_true", help="Check once for an external scheduler")
    prepare = commands.add_parser("prepare", help="Cache tomorrow's briefing")
    prepare.add_argument("--today", action="store_true")
    briefing = commands.add_parser("briefing", help="Read a prepared briefing")
    briefing.add_argument("--tomorrow", action="store_true")
    commands.add_parser("evaluate", help="Review actual results and suggested next steps")
    commands.add_parser("decisions", help="Review saved recommendations and subsequent work")
    commands.add_parser("save-plan", help="Save the current recommendations for review")
    decide = commands.add_parser("decide", help="Rate or change a study recommendation")
    decide.add_argument("task_id", type=int)
    decide.add_argument("choice", choices=decisions.RATINGS + decisions.CONTROLS)
    decide.add_argument("--at", help="Earliest start for rescheduling, YYYY-MM-DDTHH:MM")
    chat = commands.add_parser("chat", help="Ask about local notes or your planner")
    chat.add_argument("files", nargs="*")
    chat.add_argument("--question", help="Ask once and exit")
    chat.add_argument("--model", help="Use an installed Ollama model for document questions")
    demo = commands.add_parser("demo", help="Explore a disposable 30-day sample dashboard")
    demo.add_argument("--port", type=int, default=8766)
    behaviour.add_commands(commands)
    calendar = commands.add_parser("import-calendar", help="Replace imported busy times from an .ics file")
    calendar.add_argument("file", type=Path)
    export = commands.add_parser("export-calendar", help="Write a new study calendar")
    export.add_argument("file", type=Path)
    auto = commands.add_parser("auto-calendar", help="Maintain study-plan.ics after planner changes")
    auto.add_argument("mode", choices=["on", "off"])
    for command in (export, auto):
        command.add_argument("--reminder", type=int, default=15,
                             help="Minutes before each block (default 15, zero disables)")
    notice = commands.add_parser("import-notice")
    notice.add_argument("file")
    for name in ("available", "busy"):
        command = commands.add_parser(name)
        command.add_argument("start", help="YYYY-MM-DDTHH:MM")
        command.add_argument("end", help="YYYY-MM-DDTHH:MM")
    report = commands.add_parser("accuracy", help="Compare predictions with original estimates")
    report.add_argument("--subject")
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
    progress = work.add_mutually_exclusive_group()
    progress.add_argument("--remaining", type=int, help="Set revised minutes left after this session")
    progress.add_argument("--done", action="store_true", help="Mark this task complete early")
    args = parser.parse_args()
    try:
        dispatch(args)
    except (ValueError, OSError, OverflowError) as error:
        parser.error(str(error))


def dispatch(args):
    if args.command in ("decisions", "save-plan", "decide"):
        data = read_data()
        if args.command == "decisions":
            report = decisions.report(data, limit=None)
            for row in report["rows"]:
                print(f"#{row['id']} {row['time'][:19]} {row['action']} · {row['title']} "
                      f"({row['later_minutes']} min logged later)")
            print(f"Rated tasks {report['rated_tasks']} · later work on {report['worked']} · "
                  f"later completions {report['finished']}")
        else:
            if args.command == "save-plan":
                decisions.save_plan(data, datetime.now())
            else:
                decisions.record(data, args.task_id, args.choice, datetime.now(), args.at)
            save_data(data)
            print("Decision history saved.")
        return
    if args.command == "demo":
        import demo
        return demo.run(args.port)
    if args.command == "chat":
        import conversation
        return conversation.run(args)
    if args.command == "evaluate":
        import evaluation
        for heading, text in evaluation.report(read_data(), datetime.now()).items():
            print(heading)
            print("  " + text)
        return
    if args.command == "briefing-worker":
        import briefing
        at = datetime.strptime(args.at, "%H:%M").time()
        try:
            briefing.worker(at, args.once)
        except KeyboardInterrupt:
            pass
        return
    if args.command in ("prepare", "briefing"):
        import briefing
        if args.command == "prepare":
            briefing.display(briefing.prepare(today=args.today))
        else:
            day = date.today() + timedelta(days=int(args.tomorrow))
            briefing.display(briefing.cached(read_data(), day))
        return
    if args.command == "dashboard":
        from dashboard import serve
        return serve(args.port, datetime.strptime(args.brief_at, "%H:%M").time() if args.brief_at else None)
    if args.command in ("ask", "tomorrow", "feedback", "query-accuracy", "memory"):
        data = read_data()
        if behaviour.handle(data, args, datetime.now()):
            persist(data)
            if args.command == "memory" and args.action == "clear":
                import briefing
                briefing.clear()
        return
    if args.command == "import-calendar":
        import_calendar(args.file)
    elif args.command == "export-calendar":
        calendar_io.export(read_data(), args.file, args.reminder)
    elif args.command == "auto-calendar":
        data = read_data()
        if args.mode == "on":
            calendar_io.export(data, calendar_io.OUTPUT, args.reminder, replace=True)
            data["auto_reminder"] = args.reminder
        else:
            data.pop("auto_reminder", None)
            print("Automatic refresh disabled. Existing files are unchanged.")
        persist(data)
    elif args.command == "import-notice":
        import_notice(args.file)
    elif args.command in ("available", "busy"):
        add_window("availability" if args.command == "available" else "busy", args.start, args.end)
    elif args.command == "accuracy":
        print(accuracy(read_data(), args.subject))
    elif args.command == "priorities":
        show_priorities()
    elif args.command == "lectures":
        weekly_lectures(args.week_of)
    elif args.command == "record-lecture":
        record_lecture(args.task_id, args.professor, args.status)
    elif args.command == "plan":
        show_plan()
    else:
        log_work(args.task_id, args.minutes, args.done, args.remaining)
    if args.command in behaviour.COMMANDS:
        data = read_data()
        if data.get("track_queries"):
            behaviour.remember(data, behaviour.COMMANDS[args.command], datetime.now())
            persist(data)


if __name__ == "__main__":
    main()
