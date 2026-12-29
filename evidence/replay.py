"""Replay a synthetic scheduling case with the checked-out and historical CLI."""

# Standard-library dependencies keep this replay script portable.
import json
import subprocess
import sys
import tempfile
from pathlib import Path

# Resolve the repository root from this script, and use fixed future dates for deterministic output.
ROOT = Path(__file__).resolve().parents[1]
NOTICE = "AI Quiz 2099-01-06 5% 45 min\nML Assignment 2099-01-09 25% 240 min\n"


def run(script, folder, *args, answers=""):
    # Execute the CLI in its isolated temporary directory and capture text output.
    result = subprocess.run([sys.executable, "-X", "utf8", str(script), *args],
                            input=answers, cwd=folder, capture_output=True, encoding="utf8")
    # Fail visibly instead of letting a replay continue with incomplete CLI output.
    if result.returncode:
        raise RuntimeError(result.stderr)
    return result.stdout.strip()


def scenario(historical):
    # Use temporary storage so notice and study state from the replay are discarded afterward.
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        script = ROOT / "planner.py"
        if historical:
            # Load the known prior implementation directly from the local Git history.
            script = folder / "planner.py"
            script.write_bytes(subprocess.check_output(
                ["git", "show", "4f8f677:planner.py"], cwd=ROOT))

        # Seed the scenario, confirm both imports, and add a one-hour availability block.
        (folder / "notice.txt").write_text(NOTICE, encoding="utf8")
        run(script, folder, "import-notice", "notice.txt", answers="y\ny\n")
        run(script, folder, "available", "2099-01-05T18:00", "2099-01-05T19:30")
        first = run(script, folder, "plan")
        print(first)

        # Historical and current planners are expected to produce different forecasts.
        if historical:
            # Verify the earlier planner's original, less responsive estimate.
            if "AI needs 45 more minutes" not in first or "ML needs 150 more minutes" not in first:
                raise AssertionError(first)
            return
        # Verify the current planner prioritizes AI and reports the ML shortfall.
        if "AI (#1)" not in first or "ML needs 195 more minutes" not in first:
            raise AssertionError(first)

        # Insert a 15-minute conflict and verify that the plan adjusts without changing remaining work.
        run(script, folder, "busy", "2099-01-05T18:20", "2099-01-05T18:35")
        revised = run(script, folder, "plan")
        print("\nAfter a 15-minute meeting")
        print(revised)
        # The meeting should remove AI's conflict and increase ML's unmet study time.
        if "AI needs" in revised or "ML needs 210 more minutes" not in revised:
            raise AssertionError(revised)

        # Check that planning is a projection rather than a mutation of persisted task estimates.
        state = json.loads((folder / "study_data.json").read_text(encoding="utf8"))
        if [task["remaining_minutes"] for task in state["tasks"]] != [45, 240]:
            raise AssertionError("Planning changed remaining work")


if __name__ == "__main__":
    if "--compare" in sys.argv:
        # Optionally replay the commit that predates the current implementation.
        print("Original planner at 4f8f677")
        scenario(True)
    print("\nCurrent planner")
    scenario(False)
