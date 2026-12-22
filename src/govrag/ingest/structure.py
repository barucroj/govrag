"""Split an EU regulation into recitals, articles and annexes."""

import re
from dataclasses import dataclass

from govrag.ingest.extract import Page

_RECITALS_START = re.compile(r"^Whereas:?$")
_ARTICLES_START = re.compile(r"^HAVE ADOPTED THIS REGULATION:?$")
_RECITAL = re.compile(r"^\((\d+)\)(\s|$)")
_ARTICLE = re.compile(r"^Article (\d+)$")
_ANNEX = re.compile(r"^ANNEX ([IVXL]+)$")


@dataclass(frozen=True)
class Section:
    """The part of one recital, article or annex that sits on one page."""

    kind: str | None  # "recital", "article", "annex", or None for other text
    number: str | None
    page: int | None
    text: str


def split_eu_regulation(pages: list[Page]) -> list[Section]:
    """Cut pages wherever a recital, article or annex starts.

    Recitals and articles must appear in numerical order, so footnote markers and
    cross-references at the start of a line are not taken as new sections.
    """
    sections: list[Section] = []
    part = "front"  # front -> recitals -> articles -> annexes
    kind: str | None = None
    number: str | None = None
    expected = 1

    for page in pages:
        lines: list[str] = []
        for line in page.text.splitlines():
            stripped = line.strip()
            start: tuple[str | None, str | None] | None = None
            if part == "front" and _RECITALS_START.match(stripped):
                part = "recitals"
            elif part in ("front", "recitals") and _ARTICLES_START.match(stripped):
                part, expected, start = "articles", 1, (None, None)
            elif part == "recitals":
                found = _RECITAL.match(stripped)
                if found and int(found[1]) == expected:
                    start, expected = ("recital", found[1]), expected + 1
            elif part == "articles":
                if (found := _ARTICLE.match(stripped)) and int(found[1]) == expected:
                    start, expected = ("article", found[1]), expected + 1
                elif found := _ANNEX.match(stripped):
                    part, start = "annexes", ("annex", found[1])
            elif part == "annexes" and (found := _ANNEX.match(stripped)):
                start = ("annex", found[1])

            if start is not None:
                _close(sections, kind, number, page.number, lines)
                kind, number = start
                lines = []
            lines.append(line)
        _close(sections, kind, number, page.number, lines)
    return sections


def _close(
    sections: list[Section],
    kind: str | None,
    number: str | None,
    page: int | None,
    lines: list[str],
) -> None:
    text = "\n".join(lines).strip()
    if text:
        sections.append(Section(kind=kind, number=number, page=page, text=text))
