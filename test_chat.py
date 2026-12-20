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

    def test_followup(self):
        from conversation import Conversation
        chat = Conversation([self.path])
        self.assertIn("L2", chat.reply("Explain entropy"))
        self.assertIn("____", chat.reply("quiz me on that"))
        self.assertIn("No matching", chat.reply("planets"))
        self.assertIn("Key excerpts", chat.reply("summary"))

    def test_model(self):
        from conversation import Conversation
        from unittest.mock import patch
        chat = Conversation([self.path], "test")
        with patch("conversation.generate", return_value="Generated [1]"):
            self.assertIn("Sources", chat.reply("trees"))
        with patch("conversation.generate", side_effect=ConnectionError):
            self.assertIn("unavailable", chat.reply("trees"))

    def test_planner(self):
        from conversation import Conversation
        from unittest.mock import patch
        import storage
        with patch.object(storage, "DATA_FILE", self.path.parent/"study_data.json"):
            chat = Conversation([])
            self.assertIn("[lectures]", chat.reply("Any lectures today?"))
            self.assertIn("[lectures]", chat.reply("And tomorrow?"))
            self.assertFalse(storage.DATA_FILE.exists())
