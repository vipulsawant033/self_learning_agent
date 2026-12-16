"""Local iCalendar exchange for study sessions and one-off busy events."""
import re
from datetime import datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from scheduling import parse_time, study_planner

OUTPUT = Path("study-plan.ics")
PRODUCER = "-//Self Learning Agent//Study Planner//EN"


def escape(text):
    return (text.replace("\\", "\\\\").replace("\r", "").replace("\n", "\\n")
            .replace(",", "\\,").replace(";", "\\;"))


def fold(line):
    """Fold at 75 octets without splitting a UTF-8 character."""
    part = bytearray()
    for char in line:
        raw = char.encode()
        if len(part) + len(raw) > 75:
            yield bytes(part)
            part = bytearray(b" ")
        part.extend(raw)
    yield bytes(part)


def render(plan, reminder):
    if not 0 <= reminder <= 10080:
        raise ValueError("Reminder must be between 0 and 10080 minutes")
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    lines = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:" + PRODUCER]
    for block in plan:
        start = parse_time(block["start"]).strftime("%Y%m%dT%H%M%S")
        end = parse_time(block["end"]).strftime("%Y%m%dT%H%M%S")
        title = escape(f"Study {block['title']} (#{block['task_id']})")
        lines.extend(["BEGIN:VEVENT", f"UID:study-{block['task_id']}-{start}@study-planner.local",
                      "DTSTAMP:" + stamp, "DTSTART:" + start, "DTEND:" + end,
                      "SUMMARY:" + title])
        if reminder:
            lines.extend(["BEGIN:VALARM", f"TRIGGER:-PT{reminder}M", "ACTION:DISPLAY",
                          "DESCRIPTION:" + title, "END:VALARM"])
        lines.append("END:VEVENT")
    lines.append("END:VCALENDAR")
    return b"".join(part + b"\r\n" for line in lines for part in fold(line))


def export(data, path, reminder, replace=False):
    if path.suffix.lower() != ".ics":
        raise ValueError("Choose an .ics output file")
    plan, left = study_planner(data)
    content = render(plan, reminder)
    if replace and path.exists():
        if not path.read_bytes().startswith(
                f"BEGIN:VCALENDAR\r\nVERSION:2.0\r\nPRODID:{PRODUCER}\r\n".encode()):
            raise ValueError(f"Refusing to overwrite unrelated file {path}")
        temp = path.with_suffix(".ics.tmp")
        with temp.open("xb") as stream:
            stream.write(content)
        temp.replace(path)
    else:
        with path.open("xb") as stream:
            stream.write(content)
    print(f"Exported {len(plan)} study blocks to {path}")
    for task in left:
        print(f"SHORTFALL: {task['title']} needs {task['remaining_minutes']} more minutes")


def local_time(field, value):
    zone = re.search(r'(?:^|;)TZID="?([^";]+)', field, re.I)
    if re.fullmatch(r"\d{8}", value):
        return datetime.strptime(value, "%Y%m%d")
    dt = datetime.strptime(value.removesuffix("Z"), "%Y%m%dT%H%M%S")
    if dt.second:
        raise ValueError("Calendar times must use whole minutes")
    if value.endswith("Z"):
        dt = dt.replace(tzinfo=timezone.utc)
    elif zone:
        try:
            dt = dt.replace(tzinfo=ZoneInfo(zone[1]))
        except ZoneInfoNotFoundError:
            raise ValueError(f"Unknown time zone {zone[1]}. Export in UTC or install tzdata.") from None
    return dt.astimezone().replace(tzinfo=None) if dt.tzinfo else dt


def busy_event(fields):
    if (fields.get("STATUS", "").upper() == "CANCELLED"
            or fields.get("TRANSP", "").upper() == "TRANSPARENT"
            or fields.get("UID", "").endswith("@study-planner.local")):
        return None
    if fields.keys() & {"RRULE", "RDATE", "RECURRENCE-ID", "DURATION"}:
        raise ValueError("Expand recurring events and use explicit end times before importing")
    if "DTSTART" not in fields:
        raise ValueError("Missing calendar start")
    start = local_time(*fields["DTSTART"])
    if "DTEND" in fields:
        end = local_time(*fields["DTEND"])
    elif len(fields["DTSTART"][1]) == 8:
        end = start + timedelta(days=1)
    else:
        raise ValueError("Missing calendar end")
    if end <= start:
        raise ValueError("Calendar end must follow start")
    return dict(start=start.isoformat(timespec="minutes"), end=end.isoformat(timespec="minutes"))


def read_busy(path):
    """Validate the full snapshot before replacing previously imported times."""
    text = re.sub(r"\n[ \t]", "", path.read_text(encoding="utf-8-sig"))
    stack, windows = [], []
    lines = text.strip().splitlines()
    if not lines or lines[0].upper() != "BEGIN:VCALENDAR" or lines[-1].upper() != "END:VCALENDAR":
        raise ValueError("Expected an iCalendar file")
    for line in lines:
        if not line:
            continue
        field, sep, value = line.partition(":")
        if not sep:
            raise ValueError("Invalid calendar property")
        key = field.split(";")[0].upper()
        if key == "BEGIN":
            stack.append(value.upper())
            if stack[-1] == "VEVENT":
                fields = {}
        elif key == "END":
            if not stack or stack.pop() != value.upper():
                raise ValueError("Mismatched calendar component")
            if value.upper() == "VEVENT":
                window = busy_event(fields)
                if window and window not in windows:
                    windows.append(window)
        elif key == "PRODID" and value == PRODUCER:
            raise ValueError("Import your external calendar, not the planner export")
        elif stack and stack[-1] == "VEVENT":
            fields[key] = (field, value) if key in ("DTSTART", "DTEND") else value
    if stack:
        raise ValueError("Incomplete calendar")
    return windows
