"""Check basic document structure for the local dashboard pages."""
import unittest
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path


class Page(HTMLParser):
    def __init__(self, content):
        super().__init__()
        self.elements = []
        self.feed(content)

    def handle_starttag(self, tag, attrs):
        self.elements.append((tag, dict(attrs)))


class PresentationTests(unittest.TestCase):
    def test_landmarks_and_unique_ids(self):
        for name in ("index.html", "simulation.html"):
            with self.subTest(page=name):
                page = Page((Path(__file__).parent/"web"/name).read_text(encoding="utf8"))
                ids = Counter(attrs["id"] for _, attrs in page.elements if "id" in attrs)
                self.assertTrue(all(count == 1 for count in ids.values()), ids)
                self.assertEqual(sum(tag == "main" for tag, _ in page.elements), 1)
                self.assertTrue(any(tag == "a" and attrs.get("href") == "#mainContent"
                                    for tag, attrs in page.elements))
                for tag, attrs in page.elements:
                    if tag == "dialog":
                        self.assertTrue(attrs.get("aria-label") or attrs.get("aria-labelledby"))
                        if "aria-labelledby" in attrs:
                            self.assertIn(attrs["aria-labelledby"], ids)
