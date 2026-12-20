import tempfile
import unittest
from pathlib import Path

from documents import passages, search


class DocumentTests(unittest.TestCase):
    def setUp(self):
        folder = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.path = folder / "notes.md"
        self.path.write_text("Trees split features.\nEntropy measures uncertainty.\n", encoding="utf8")
        self.rows = passages(self.path)

    def test_source(self):
        self.assertEqual(search(self.rows, "What is entropy?"),
                         [("notes.md L2", "Entropy measures uncertainty.")])
        self.assertEqual(search(self.rows, "planets"), [])

    def test_empty(self):
        self.path.write_text("")
        with self.assertRaises(ValueError):
            passages(self.path)
