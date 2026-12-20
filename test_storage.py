import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import storage


class StorageTests(unittest.TestCase):
    def setUp(self):
        folder = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.path = folder / "study_data.json"
        self.enterContext(patch.object(storage, "DATA_FILE", self.path))
        self.legacy = dict(tasks=[], history=[dict(kind="quiz", actual_minutes=15)],
                           busy=[], availability=[])
        storage.save_data(self.legacy)

    def test_legacy_round_trip(self):
        self.assertEqual(storage.read_data(), self.legacy)
        storage.save_data(dict(storage.read_data(), display_name="Ada"))
        self.assertEqual(storage.read_data()["history"], self.legacy["history"])

    def test_failed_write_preserves_original(self):
        for target in ("storage.os.fsync", "storage.Path.replace"):
            with self.subTest(target=target), patch(target, side_effect=OSError("disk error")):
                with self.assertRaises(OSError):
                    storage.save_data(dict(self.legacy, display_name="Ada"))
                self.assertEqual(storage.read_data(), self.legacy)
                self.assertEqual(list(self.path.parent.iterdir()), [self.path])

    def test_invalid_number(self):
        with self.assertRaises(ValueError):
            storage.save_data(dict(self.legacy, score=float("nan")))
        self.assertEqual(storage.read_data(), self.legacy)
