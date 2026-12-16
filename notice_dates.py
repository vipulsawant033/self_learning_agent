"""Parse common English course notices using local calendar dates."""
import re
from datetime import date, datetime, time, timedelta

WEEK = "monday tuesday wednesday thursday friday saturday sunday".split()
MONTHS = "january february march april may june july august september october november december".split()
MONTH = "(?:" + "|".join(MONTHS + [m[:3] for m in MONTHS]) + ")"
DAY = r"\d{1,2}(?:st|nd|rd|th)?"
DATE = re.compile(
    rf"\b(?:\d{{4}}-\d{{2}}-\d{{2}}|today|tomorrow|(?:next )?(?:{'|'.join(WEEK)})|"
    rf"(?:{DAY} {MONTH}|{MONTH} {DAY}),? \d{{4}})(?:\b|(?=T\d))", re.I)
CLOCK = re.compile(
    r"(?<!\w)(noon|midnight|\d{1,2}(?::\d{2})?\s*(?:am|pm)|\d{1,2}:\d{2})\b", re.I)


def calendar_day(value, today):
    value = value.lower().removeprefix("next ")
    if value in WEEK:
        return today + timedelta(days=(WEEK.index(value) - today.weekday()) % 7 or 7)
    if value in ("today", "tomorrow"):
        return today + timedelta(days=int(value == "tomorrow"))
    if "-" in value:
        return date.fromisoformat(value)
    first, second, year = value.replace(",", "").split()
    month, day = (first, second) if first.isalpha() else (second, first)
    number = next(i for i, name in enumerate(MONTHS, 1) if name.startswith(month))
    return date(int(year), number, int(re.match(r"\d+", day)[0]))


def deadline(line, today):
    dates = list(DATE.finditer(line))
    if len(dates) != 1:
        raise ValueError(f"Expected one supported date in {line!r}")
    match = dates[0]
    day = calendar_day(match[0], today)
    rest = line[match.end():]
    if re.match(r"T\d", rest, re.I):
        rest = rest[1:]
    clocks = CLOCK.findall(line[:match.start()] + " " + rest)
    if len(clocks) > 1 or re.search(r"\d+:\d+:|\d+:\d(?!\d)|\d+:\d{3}", line):
        raise ValueError(f"Expected one time with minute precision in {line!r}")
    if not clocks:
        if re.match(r"\s*(?:at\b|by\b|\d+:)", rest, re.I):
            raise ValueError(f"Unsupported time in {line!r}")
        return datetime.combine(day, time()), match.start()
    clock = clocks[0].lower().replace(" ", "")
    clock = {"noon": "12:00", "midnight": "00:00"}.get(clock, clock)
    if clock.endswith(("am", "pm")):
        hour, _, minute = clock[:-2].partition(":")
        if not 1 <= int(hour) <= 12:
            raise ValueError(f"Invalid 12-hour time in {line!r}")
        hour = int(hour) % 12 + 12 * int(clock.endswith("pm"))
        when = time(hour, int(minute or 0))
    else:
        when = time.fromisoformat(clock.zfill(5))
    return datetime.combine(day, when), match.start()
