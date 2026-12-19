"""Remove repeated page headers and footers, and normalize whitespace."""

import math
import re
from dataclasses import replace

from govrag.ingest.extract import Page

# Lines longer than this are body text, never headers or footers.
MAX_BOILERPLATE_LINE_LENGTH = 120


def remove_repeated_lines(pages: list[Page]) -> list[Page]:
    """Drop lines that repeat on many pages, such as running headers and footers.

    Digits are ignored when comparing lines, so "Page 1 ..." and "Page 2 ..." match.
    A line is removed when it appears on at least half of the pages (and at least
    two of them). Documents with fewer than two pages are returned unchanged.
    """
    if len(pages) < 2:
        return pages

    threshold = max(2, math.ceil(len(pages) / 2))
    pages_containing: dict[str, int] = {}
    for page in pages:
        for key in {_line_key(line) for line in _lines(page.text)}:
            if key:
                pages_containing[key] = pages_containing.get(key, 0) + 1

    repeated = {key for key, count in pages_containing.items() if count >= threshold}
    return [
        replace(
            page,
            text="\n".join(
                line
                for line in _lines(page.text)
                if not (
                    len(line) <= MAX_BOILERPLATE_LINE_LENGTH
                    and _line_key(line) in repeated
                )
            ),
        )
        for page in pages
    ]


def normalize_whitespace(text: str) -> str:
    """Collapse runs of spaces, trim each line and keep at most one blank line in a row."""
    lines = [re.sub(r"[ \t]+", " ", line).strip() for line in text.splitlines()]
    text = "\n".join(lines)
    return re.sub(r"\n{3,}", "\n\n", text).strip()


def _lines(text: str) -> list[str]:
    return [line.strip() for line in text.splitlines() if line.strip()]


def _line_key(line: str) -> str:
    return re.sub(r"\d+", "#", line.strip()).lower()
