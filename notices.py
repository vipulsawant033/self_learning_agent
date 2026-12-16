import re
from datetime import date

from notice_dates import deadline


def course_tracker(notice, today=None):
    """Extract one reviewable item per line, preserving the original wording."""
    today = today or date.today()
    candidates = []
    for source in notice.splitlines():
        tag = re.match(r"\s*\[([^]]+)\]", source)
        line = source[tag.end():].strip() if tag else source.strip()
        kind = re.search(r"\b(assignment|quiz|lecture|homework|problem set)\b", line, re.I)
        if not kind:
            continue
        due, position = deadline(line, today)
        prefix = line[:kind.start()].strip(" -:")
        detail = re.split(r"\b(?:due|by|on|at|is due)\b", line[kind.end():position], flags=re.I)[0]
        subject = tag[1].strip() if tag else prefix
        category = kind[1].lower()
        if category in ("homework", "problem set"):
            category = "assignment"
        weight = re.search(r"(-?\d+(?:\.\d+)?)\s*(%|percent\b|marks?\b)", line, re.I)
        duration = re.search(r"(-?\d+(?:\.\d+)?)\s*(min(?:ute)?s?|hrs?|hours?|h)\b", line, re.I)
        minutes = 60
        if duration:
            minutes = float(duration[1]) * (60 if duration[2].lower().startswith("h") else 1)
            if minutes <= 0 or not minutes.is_integer():
                raise ValueError("Duration must be positive whole minutes")
        if weight and float(weight[1]) < 0:
            raise ValueError("Weight cannot be negative")
        if weight and weight[2].lower() in ("%", "percent") and float(weight[1]) > 100:
            raise ValueError("Grade percentage cannot exceed 100")
        unit = weight[2].lower() if weight else None
        candidates.append({
            "kind": category,
            "subject": subject,
            "title": prefix or detail.strip(" -:") or f"{subject} {kind[1]}".strip(),
            "due": due.isoformat(timespec="minutes"),
            "weight": float(weight[1]) if weight else None,
            "weight_unit": "%" if unit == "percent" else unit,
            "estimated_minutes": int(minutes),
            "source": source.strip(),
        })
    return candidates
