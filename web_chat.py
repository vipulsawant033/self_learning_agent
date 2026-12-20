"""Bounded, per-tab document sessions for the local HTTP server."""
import base64
from pathlib import Path
from secrets import token_hex
from tempfile import TemporaryDirectory
from time import monotonic

from conversation import Conversation


class Chats:
    def __init__(self):
        self.sessions = {}

    def respond(self, body):
        now = monotonic()
        self.sessions = {k: v for k, v in self.sessions.items() if now-v[0] < 1800}
        key = body.get("session")
        if key and key not in self.sessions:
            raise ValueError("Session expired. Clear chat and retry.")
        if body.get("clear"):
            self.sessions.pop(key, None)
            return {}
        chat = self.sessions[key][1] if key else Conversation([])
        if "file" in body:
            name = body["file"]
            if (not name or Path(name).name != name or any(c in name for c in "/\\:")
                    or Path(name).suffix.lower() not in (".pdf", ".md", ".txt")):
                raise ValueError("Choose a text, Markdown or PDF file.")
            content = base64.b64decode(body["content"], validate=True)
            if len(content) > 2_000_000:
                raise ValueError("Maximum upload is 2 MB.")
            with TemporaryDirectory() as folder:
                path = Path(folder) / name
                path.write_bytes(content)
                chat = Conversation([path])
            answer = f"Loaded {name}. Ask a question, request a summary or try 'quiz me'."
        else:
            question = body["question"].strip()
            if not 1 <= len(question) <= 1000:
                raise ValueError("Enter a question of up to 1000 characters.")
            answer = chat.reply(question)
        if not key and len(self.sessions) >= 8:
            del self.sessions[min(self.sessions, key=lambda k: self.sessions[k][0])]
        key = key or token_hex(24)
        self.sessions[key] = (now, chat)
        return dict(session=key, answer=answer)
