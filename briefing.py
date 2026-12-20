"""Prepare local briefings without writing to the planner's source records."""
import hashlib
import json
from datetime import datetime, timedelta
from tempfile import NamedTemporaryFile
from pathlib import Path

import behaviour
import storage
from scheduling import study_planner


def fingerprint(data):
    return hashlib.sha256(json.dumps(data, sort_keys=True).encode()).hexdigest()


def build(data, now, day):
    if day == now.date():
        # Catch-up runs must not present tomorrow's predictions as today's.
        ranked = []
        details = behaviour.context(data, day, now)
    else:
        ranked, details = behaviour.forecast(data, now)
    _, left = study_planner(data, now)
    risks = [f"{t['title']} (#{t['id']}) needs {t['remaining_minutes']} more minutes by {t['due']}"
             for t in left]
    sections = []
    reasons = {topic: reason for _, topic, reason in ranked}
    for topic in dict.fromkeys([*reasons, *details]):
        if details[topic] or topic in reasons:
            sections.append(dict(question=behaviour.QUESTIONS[topic], reason=reasons.get(topic, ""),
                                 lines=details[topic]))
    return dict(day=day.isoformat(), prepared=now.isoformat(timespec="minutes"),
                source=fingerprint(data), risks=risks, sections=sections)


def cache_path(day):
    return storage.DATA_FILE.with_name(f"study-briefing-{day.toordinal() % 2}.json")


def cached(data, day):
    path = cache_path(day)
    try:
        record = json.loads(path.read_text(encoding="utf8"))
        if record["day"] != day.isoformat():
            return None
        if record["source"] != fingerprint(data):
            return dict(day=record["day"], prepared=record["prepared"], stale=True)
        return dict(day=record["day"], prepared=record["prepared"], stale=False,
                    sections=record["sections"], risks=record["risks"])
    except (FileNotFoundError, ValueError, TypeError, KeyError):
        return None


def prepare(now=None, today=False):
    now = now or datetime.now()
    day = now.date() + timedelta(days=0 if today else 1)
    data = storage.read_data()
    record = build(data, now, day)
    path = cache_path(day)
    with NamedTemporaryFile(dir=path.parent, prefix="study-briefing-", suffix=".tmp",
                            mode="w", encoding="utf8", delete=False) as temp:
        temp_path = Path(temp.name)
        try:
            json.dump(record, temp, indent=2)
        except Exception:
            temp.close()
            temp_path.unlink(missing_ok=True)
            raise
    try:
        temp_path.replace(path)
    finally:
        temp_path.unlink(missing_ok=True)
    return record


def display(record):
    if not record:
        print("No cached briefing for this day.")
        return
    print(f"Briefing for {record['day']} | prepared {record['prepared']}")
    if record.get("stale"):
        print("Planner changed. Prepare a fresh briefing.")
        return
    if not record["risks"] and not record["sections"]:
        print("No upcoming work or predictions yet.")
    for risk in record["risks"]:
        print("SHORTFALL", risk)
    for section in record["sections"]:
        print(section["question"])
        if section["reason"]:
            print("  ", section["reason"])
        for line in section["lines"] or ["No matching planner entries."]:
            print("  ", line)


def refresh(now, at):
    """Catch up on startup, then prepare tomorrow from the configured time."""
    data = storage.read_data()
    days = [now.date()]
    if now.time() >= at:
        days.append(now.date() + timedelta(days=1))
    updated = []
    for day in days:
        existing = cached(data, day)
        # A manual preview in the morning should not suppress the evening run.
        early = (day != now.date() and existing and
                 existing["prepared"] < datetime.combine(now.date(), at).isoformat(timespec="minutes"))
        if not existing or existing["stale"] or early:
            prepare(now, today=day == now.date())
            updated.append(day)
    return updated


def worker(at, once=False, stop=None):
    from threading import Event
    import sys

    stop = stop or Event()
    print(f"Daily preparation at {at:%H:%M} local time", flush=True)
    while not stop.is_set():
        try:
            for day in refresh(datetime.now(), at):
                print(f"Prepared briefing for {day}", flush=True)
        except (ValueError, OSError, KeyError, TypeError, OverflowError) as exc:
            if once:
                raise
            print(f"Briefing failed. Retrying in one minute. {exc}", file=sys.stderr, flush=True)
        if once or stop.wait(60):
            return


def clear():
    for index in (0, 1):
        storage.DATA_FILE.with_name(f"study-briefing-{index}.json").unlink(missing_ok=True)
