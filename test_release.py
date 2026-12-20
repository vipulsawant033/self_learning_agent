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

    def test_manifest(self):
        root = Path(__file__).resolve().parent
        files = (root/"release-files.txt").read_text(encoding="ascii").splitlines()
        self.assertEqual(len(files), len(set(files)))
        for entry in files:
            self.assertTrue((root/entry).is_file(), entry)
            self.assertFalse(entry.endswith((".ics", ".tmp", ".pdf")))
            if entry.endswith(".json"):
                self.assertEqual(entry, "evidence/benchmark-v1.json")
        for required in ("AGENTS.md", "CODEX_EVIDENCE_PACK.md", "Start-Demo.cmd", "VERSION"):
            self.assertIn(required, files)
