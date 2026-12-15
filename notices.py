import re
from scheduling import parse_time


DATE_PATTERN = r"(?<![0-9])\d{4}-\d{2}-\d{2}(?:[ T]\d{2}:\d{2})?(?![0-9:]|[ T][0-9]+:)"


def course_tracker(notice):
    """Extract candidates from one-item-per-line notices for human review."""
    candidates = []
    for line in notice.splitlines():
        # Only assignment, quiz, and lecture lines contain scheduling candidates.
        kind = re.search(r"\b(assignment|quiz|lecture)\b", line, re.I)
        date = re.search(DATE_PATTERN, line)
        if not kind:
            continue
        if not date:
            raise ValueError(f"Missing or invalid ISO date in {line!r}")
        # Weight and duration are optional; defaults are applied after matching.
        weight = re.search(r"(-?\d+(?:\.\d+)?)\s*(%|marks?\b)", line, re.I)
        duration = re.search(r"(-?\d+(?:\.\d+)?)\s*(min(?:ute)?s?|hrs?|hours?|h)\b", line, re.I)
        minutes = 60
        if duration:
            minutes = float(duration[1]) * (60 if duration[2].lower().startswith("h") else 1)
            if minutes <= 0 or not minutes.is_integer():
                raise ValueError("Duration must be positive whole minutes")
        if weight and float(weight[1]) < 0:
            raise ValueError("Weight cannot be negative")
        if weight and weight[2] == "%" and float(weight[1]) > 100:
            raise ValueError("Grade percentage cannot exceed 100")
        candidates.append({
            "kind": kind.group(1).lower(),
            "title": line[:kind.start()].strip(" -:") or line[kind.end():date.start()].strip(" -:") or kind.group(1).title(),
            "due": parse_time(date.group()).isoformat(timespec="minutes"),
            "weight": float(weight.group(1)) if weight else None,
            "weight_unit": weight.group(2).lower() if weight else None,
            "estimated_minutes": int(minutes),
            "source": line.strip(),
        })
    return candidates
