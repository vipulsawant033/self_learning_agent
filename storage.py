import json
import os
from tempfile import NamedTemporaryFile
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
    payload = json.dumps(data, indent=2, allow_nan=False) + "\n"
    temp = NamedTemporaryFile(mode="w", encoding="utf-8", dir=DATA_FILE.parent,
                              prefix="study_data-", suffix=".tmp", delete=False)
    path = Path(temp.name)
    try:
        with temp:
            temp.write(payload)
            temp.flush()
            os.fsync(temp.fileno())
        path.replace(DATA_FILE)
    finally:
        path.unlink(missing_ok=True)
