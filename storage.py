import json
from pathlib import Path


DATA_FILE = Path("study_data.json")


def read_data():
    """Load persisted planner data, or return an empty starter structure."""
    if DATA_FILE.exists():
        data = json.loads(DATA_FILE.read_text(encoding="utf-8"))
        if not isinstance(data, dict) or any(
            not isinstance(data.get(k), list)
            for k in ("tasks", "availability", "busy", "history")
        ):
            raise ValueError("Invalid study_data.json structure")
        return data
    return {"tasks": [], "availability": [], "busy": [], "history": []}


def save_data(data):
    """Write the complete planner state as formatted JSON."""
    temp = DATA_FILE.with_suffix(".json.tmp")
    temp.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    temp.replace(DATA_FILE)
