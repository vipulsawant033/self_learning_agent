"""Local topic memory and explainable next-day forecasts."""
import re
from collections import Counter, defaultdict
from datetime import datetime, timedelta

from scheduling import study_planner
import prediction

QUESTIONS = {
    "lectures": "Which lectures are scheduled?",
    "deadlines": "What work is due soon?",
    "plan": "When and what should I study?",
    "revision": "What should I revise?",
    "progress": "How much work have I completed?",
}
COMMANDS = {"lectures": "lectures", "priorities": "deadlines", "plan": "plan", "accuracy": "progress"}
PERIODS = ("morning", "afternoon", "evening")


def classify(query):
    for topic, pattern in [
        ("revision", r"revis\w*|review|summar\w*|practice|notes|flashcards"),
        ("progress", r"progress|completed|finished|accuracy|spent|logged"),
        ("deadlines", r"due|deadlines?|pending|assignments?|quizzes|quiz|homework|priorit\w*"),
        ("lectures", r"lectures?|class(?:es)?|professors?|cancelled"),
        ("plan", r"study|studying|plans?|schedule|free|availability"),
    ]:
        if re.search(rf"\b(?:{pattern})\b", query, re.I):
            return topic
    raise ValueError("Unrecognized question. Specify --topic " + ", ".join(QUESTIONS))


def remember(data, topic, now):
    events = data.setdefault("interactions", [])
    item = dict(id=data.get("next_interaction", 1), topic=topic,
                time=now.isoformat(timespec="seconds"))
    events.append(item)
    data["next_interaction"] = item["id"] + 1
    return item


def context(data, day, now):
    """Use the full plan so earlier work is allocated before tomorrow."""
    details = {topic: [] for topic in QUESTIONS}
    tasks = data["tasks"]
    for task in sorted(tasks, key=lambda t: t["due"]):
        due = datetime.fromisoformat(task["due"])
        label = f"{task['title']} (#{task['id']})"
        if task["kind"] == "lecture":
            if due.date() == day and task.get("lecture_status") != "cancelled":
                details["lectures"].append(f"{due:%H:%M} {label}")
            if due.date() == day - timedelta(days=1) and task.get("lecture_status") == "held":
                details["revision"].append(f"Review {label}")
        elif task["remaining_minutes"] and day <= due.date() <= day + timedelta(days=2):
            details["deadlines"].append(f"{task['due']} {label}, {task['remaining_minutes']} min left")
    plan, _ = study_planner(data, now)
    for block in plan:
        start, end = (datetime.fromisoformat(block[k]) for k in ("start", "end"))
        midnight = datetime.combine(day, datetime.min.time())
        if start < midnight + timedelta(days=1) and end > midnight:
            details["plan"].append(f"{block['start']} to {block['end']} {block['title']}")
    work = [t for t in tasks if t["kind"] != "lecture"]
    if work:
        done = sum(t["remaining_minutes"] == 0 for t in work)
        details["progress"].append(f"{done} of {len(work)} tasks complete as of now")
    return details


def legacy_forecast(data, now):
    day = now.date() + timedelta(days=1)
    details = context(data, day, now)
    days = defaultdict(dict)
    for item in data.get("interactions", []):
        when = datetime.fromisoformat(item["time"])
        if now.date() - timedelta(days=55) <= when.date() and when <= now:
            period = int(when.hour >= 12) + int(when.hour >= 17)
            days[item["topic"]].setdefault(when.date(), PERIODS[period])
    # Count distinct prior days sharing a topic with today.
    similar_days = {d for dates in days.values() if now.date() in dates
                    for d in dates if d < now.date()}
    # Evaluate first forecasts only. Count one outcome per observed day.
    past = sorted(outcomes(data, now.date()), key=lambda row: row[0]["day"])
    ranked = []
    for topic in QUESTIONS:
        history = days[topic]
        score = 0
        reasons = []
        if history:
            same = sum(d.weekday() == day.weekday() for d in history)
            score = sum(0.5 ** ((now.date() - d).days / 14) for d in history) + 2 * same
            followups = sum(d + timedelta(days=1) in history for d in similar_days)
            if followups:
                score += 2 * followups / len(similar_days)
                reasons.append(f"followed similar days {followups}/{len(similar_days)} times")
            period = Counter(history.values()).most_common(1)[0][0]
            reasons.append(f"{len(history)} active day(s), {same} on {day:%A}, usually {period}")
        if details[topic] and topic != "progress":
            score += 2
            reasons.append("planner context")
        votes = [f["votes"][topic] for f in data.get("forecasts", [])
                 if topic in f.get("votes", {}) and (day - timedelta(days=56)).isoformat() < f["day"] <= day.isoformat()]
        if votes:
            score += 0.5 * sum(votes[-5:])
            reasons.append(f"recent feedback {sum(votes[-5:]):+d}")
        hits = [topic in seen for record, seen in past if topic in record["topics"]][-8:]
        if len(hits) >= 3 and score > 0:
            # Cap the adjustment at 25% so context and explicit votes still matter.
            score *= 0.75 + 0.5 * sum(hits) / len(hits)
            reasons.append(f"matched {sum(hits)}/{len(hits)} recent observed forecasts")
        if score > 0 and (history or details[topic]):
            ranked.append((score, topic, ", ".join(reasons)))
    ranked.sort(key=lambda row: -row[0])
    return ranked[:3], details


def forecast_details(data, now):
    legacy, details = legacy_forecast(data, now)
    ranked, metadata = prediction.rank(data, now, details, QUESTIONS, legacy)
    return ranked, details, metadata


def forecast(data, now):
    ranked, details, _ = forecast_details(data, now)
    return ranked, details


def save_forecast(data, now):
    day = (now.date() + timedelta(days=1)).isoformat()
    ranked, details, metadata = forecast_details(data, now)
    if not ranked:
        return ranked, details, metadata
    records = data.setdefault("forecasts", [])
    if not any(f["day"] == day for f in records):
        records.append(dict(day=day, topics=[t for _, t, _ in ranked], votes={},
                            candidate_topics=metadata["candidate_topics"],
                            baseline_topics=metadata["baseline_topics"]))
    record = next(f for f in records if f["day"] == day)
    record["latest"] = [t for _, t, _ in ranked]
    return ranked, details, metadata


def predict_tomorrow(data, now):
    day = (now.date() + timedelta(days=1)).isoformat()
    ranked, details, metadata = save_forecast(data, now)
    print(f"Tomorrow {day}")
    if not ranked:
        print("No forecast yet. Add a question with ask or enter upcoming work.")
        return
    print(f"Candidate confidence {metadata['confidence']} ({metadata['confidence_score']}/100 heuristic); "
          f"{metadata['observed_days']} observed days.")
    if metadata["routine_changed"]:
        print("Recent topic mix differs from the earlier routine.")
    if metadata["fallback"]:
        print("Using previous ranking:", metadata["reason"])
    for rank, (_, topic, reason) in enumerate(ranked, 1):
        print(f"{rank}. [{topic}] {QUESTIONS[topic]} ({reason})")
        for line in details[topic]:
            print("   " + line)
        if not details[topic]:
            print("   No matching planner entries.")


def outcomes(data, today):
    observed = defaultdict(set)
    for event in data.get("interactions", []):
        observed[event["time"][:10]].add(event["topic"])
    for record in data.get("forecasts", []):
        day = record["day"]
        if day < today.isoformat() and observed[day]:
            yield record, observed[day]


def report(data, today):
    rows = list(outcomes(data, today))
    total = len(rows)
    first = sum(record["topics"][0] in seen for record, seen in rows)
    hits = sum(bool(seen.intersection(record["topics"])) for record, seen in rows)
    if total:
        print(f"Observed forecast days {total} | first choice matched {first}/{total} | "
              f"any suggestion matched {hits}/{total}")
    else:
        print("No finished forecast days with recorded questions yet.")


def add_commands(commands):
    ask = commands.add_parser("ask", help="Answer and remember a planner question")
    ask.add_argument("question")
    ask.add_argument("--topic", choices=QUESTIONS)
    commands.add_parser("tomorrow", help="Predict tomorrow's questions and show relevant information")
    commands.add_parser("query-accuracy", help="Evaluate first forecasts on completed days")
    feedback = commands.add_parser("feedback", help="Rate a topic from the latest forecast")
    feedback.add_argument("topic", choices=QUESTIONS)
    feedback.add_argument("rating", choices=["useful", "irrelevant"])
    memory = commands.add_parser("memory", help="Inspect, correct or remove local query memory")
    actions = memory.add_subparsers(dest="action", required=True)
    actions.add_parser("list")
    actions.add_parser("clear").add_argument("--yes", action="store_true", required=True)
    actions.add_parser("track").add_argument("mode", choices=["on", "off"])
    actions.add_parser("forget").add_argument("id", type=int)
    correct = actions.add_parser("correct")
    correct.add_argument("id", type=int)
    correct.add_argument("topic", choices=QUESTIONS)


def manage(data, args):
    events = data.get("interactions", [])
    if args.action == "list":
        print("Automatic tracking", "on" if data.get("track_queries") else "off")
        for event in events:
            print(f"#{event['id']} {event['time']} {event['topic']}")
        for f in data.get("forecasts", []):
            print(f"{f['day']} first forecast {f['topics']} feedback {f['votes']}")
        return False
    if args.action == "track":
        data["track_queries"] = args.mode == "on"
        print("Automatic tracking", args.mode)
    elif args.action == "clear":
        for key in ("interactions", "forecasts", "track_queries", "next_interaction"):
            data.pop(key, None)
        print("Query memory cleared and automatic tracking disabled.")
    else:
        item = next((e for e in events if e["id"] == args.id), None)
        if not item:
            raise ValueError("Unknown memory ID")
        if args.action == "forget":
            events.remove(item)
        else:
            item["topic"] = args.topic
        print("Updated query memory.")
    return True


def handle(data, args, now):
    if args.command == "memory":
        return manage(data, args)
    if args.command == "query-accuracy":
        report(data, now.date())
        return False
    if args.command == "tomorrow":
        predict_tomorrow(data, now)
    elif args.command == "feedback":
        last = next(iter(reversed(data.get("forecasts", []))), None)
        if not last or args.topic not in last.get("latest", last["topics"]):
            raise ValueError("Choose a topic shown in the latest forecast")
        last["votes"][args.topic] = 1 if args.rating == "useful" else -1
        print(f"Updated feedback for {last['day']} {args.topic}")
    elif args.command == "ask":
        topic = args.topic or classify(args.question)
        tomorrow = re.search(r"\btomorrow\b", args.question, re.I)
        day = now.date() + timedelta(days=1 if tomorrow else 0)
        lines = context(data, day, now)[topic]
        item = remember(data, topic, now)
        print(f"Recorded #{item['id']} [{topic}] for query on {day}")
        print("\n".join(lines) or "No matching planner entries.")
    return True
