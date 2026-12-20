import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


class ReleaseTests(unittest.TestCase):
    def test_version_outside_checkout(self):
        root = Path(__file__).resolve().parent
        version = (root / "VERSION").read_text(encoding="ascii").strip()
        self.assertRegex(version, r"^\d+\.\d+\.\d+$")
        with tempfile.TemporaryDirectory() as folder:
            result = subprocess.run([sys.executable, str(root/"planner.py"), "--version"],
                                    cwd=folder, check=True, capture_output=True, text=True)
            self.assertEqual(result.stdout.strip(), "Study Planner " + version)
            self.assertFalse(list(Path(folder).iterdir()))
