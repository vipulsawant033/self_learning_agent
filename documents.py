"""Session-only document extraction and passage retrieval."""
import re
from collections import Counter
from math import log
from pathlib import Path


def passages(filename):
    path = Path(filename)
    if path.stat().st_size > 20_000_000:
        raise ValueError("Choose a file under 20 MB")
    suffix = path.suffix.lower()
    if suffix in (".txt", ".md"):
        pages = [path.read_text(encoding="utf-8-sig")]
    elif suffix == ".pdf":
        try:
            from pypdf import PdfReader
        except ImportError:
            raise ValueError("PDF support requires python -m pip install pypdf") from None
        try:
            pages = [page.extract_text() or "" for page in PdfReader(str(path)).pages]
        except Exception as exc:
            raise ValueError(f"Cannot read PDF {path.name}") from exc
    else:
        raise ValueError("Use .txt, .md or a text-based .pdf")
    result = []
    for page, text in enumerate(pages, 1):
        for number, line in enumerate(text.splitlines(), 1):
            location = f"p{page}" if suffix == ".pdf" else f"L{number}"
            for sentence in re.split(r"(?<=[.!?])\s+", line.strip()):
                for start in range(0, len(sentence), 800):
                    part = sentence[start:start+800].strip()
                    if part:
                        result.append((f"{path.name} {location}", part))
    if not result:
        raise ValueError(f"No text found in {path.name}. Scans require OCR first.")
    return result


STOP = set("a an the is are in of and or for to do does what how why when who me my about "
           "from tell please explain more it that this on i can you notes summarize summary "
           "give make practice questions quiz with generate these those them document file key points summarise".split())


def words(text):
    return set(re.findall(r"\w+", text.casefold())) - STOP


def search(rows, query, limit=4):
    """Prefer distinctive terms and keep citations attached to exact excerpts."""
    tokens = [words(text) for _, text in rows]
    counts = Counter(term for terms in tokens for term in terms)
    wanted = words(query)
    scores = [sum(log(1 + len(rows)/counts[w]) for w in terms & wanted) for terms in tokens]
    order = sorted(range(len(rows)), key=lambda i: -scores[i])
    return [rows[i] for i in order if scores[i]][:limit]
