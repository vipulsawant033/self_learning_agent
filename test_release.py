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
                self.assertIn(entry, ("evidence/benchmark-v1.json", "evidence/prediction-benchmark-v2.json"))
        for required in ("AGENTS.md", "CODEX_EVIDENCE_PACK.md", "Start-Demo.cmd", "VERSION"):
            self.assertIn(required, files)

class PackagingTests(unittest.TestCase):
    def setUp(self):
        import io
        import zipfile
        from unittest.mock import patch
        import build_release

        self.root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.enterContext(patch.object(build_release, "ROOT", self.root))
        archive = io.BytesIO()
        with zipfile.ZipFile(archive, "w") as source:
            source.writestr("Start-Demo.cmd", b"echo demo\n")
            source.writestr("private.txt", b"excluded")
        self.git = self.enterContext(patch.object(build_release, "git"))
        self.git.side_effect = [b"", b"a"*40, b"1.0.0", b"Start-Demo.cmd", archive.getvalue()]
        # Avoid invoking this suite recursively from the extracted fixture.
        self.smoke = self.enterContext(patch.object(build_release, "smoke"))
        self.build = build_release.build

    def test_verified_archive(self):
        import hashlib
        import zipfile

        def inspect(folder):
            self.assertEqual((folder/"REVISION").read_text().strip(), "a"*40)
            self.assertEqual((folder/"Start-Demo.cmd").read_bytes(), b"echo demo\r\n")
            self.assertFalse((folder/"private.txt").exists())

        self.smoke.side_effect = inspect
        self.build()
        self.smoke.assert_called_once()
        archive = self.root/"dist"/"study-planner-1.0.0.zip"
        with zipfile.ZipFile(archive) as package:
            self.assertIsNone(package.testzip())
        digest = hashlib.sha256(archive.read_bytes()).hexdigest()
        self.assertEqual(archive.with_suffix(".zip.sha256").read_text().strip(),
                         f"{digest}  {archive.name}")

    def test_failed_smoke_does_not_publish(self):
        self.smoke.side_effect = RuntimeError("demo failed")
        with self.assertRaisesRegex(RuntimeError, "demo failed"):
            self.build()
        self.assertEqual(list((self.root/"dist").iterdir()), [])

    def test_reject_unsafe_manifest(self):
        # Use a valid empty archive to exercise the path check.
        import io
        import zipfile
        empty = io.BytesIO()
        zipfile.ZipFile(empty, "w").close()
        self.git.side_effect = [b"", b"a"*40, b"1.0.0", b"../private.txt", empty.getvalue()]
        with self.assertRaisesRegex(ValueError, "private.txt"):
            self.build()
        self.smoke.assert_not_called()
