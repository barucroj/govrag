"""Split documents at their own boundaries: articles, numbered sections and clauses."""

import re
from dataclasses import dataclass

from govrag.ingest.extract import Page

_RECITALS_START = re.compile(r"^Whereas:?$")
_ARTICLES_START = re.compile(r"^HAVE ADOPTED THIS REGULATION:?$")
_RECITAL = re.compile(r"^\((\d+)\)(\s|$)")
_ARTICLE = re.compile(r"^Article (\d+)$")
_ANNEX = re.compile(r"^ANNEX ([IVXL]+)$")
_NUMBERED_SECTION = re.compile(r"^(?:#+ )?(\d+)\. \S")
_NUMBERED_CLAUSE = re.compile(r"^(?:\*\*)?(\d+)\.(\d+) \S")


@dataclass(frozen=True)
class Section:
    """The part of one unit, such as an article or a clause, that sits on one page."""

    kind: str | None  # "recital", "article", "annex", "section", "clause" or None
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


def split_numbered_clauses(pages: list[Page]) -> list[Section]:
    """Cut a document at its numbered sections ("7. Logging") and clauses ("7.1 Retention").

    Each clause starts with the title of its section, which says what it is about.
    Numbers must follow in order, so a figure at the start of a line is not a new clause.
    """
    sections: list[Section] = []
    kind: str | None = None
    number: str | None = None
    title = ""
    section, clause = 0, 0

    for page in pages:
        lines: list[str] = []
        for raw_line in page.text.splitlines():
            line = raw_line.strip()
            if line == "---":
                continue
            found = _NUMBERED_SECTION.match(line)
            if found and int(found[1]) == section + 1:
                _close(sections, kind, number, page.number, lines)
                section, clause, title = section + 1, 0, line
                kind, number, lines = "section", found[1], [line]
                continue
            found = _NUMBERED_CLAUSE.match(line)
            if found and (int(found[1]), int(found[2])) == (section, clause + 1):
                _close(sections, kind, number, page.number, lines)
                clause += 1
                kind, number, lines = "clause", f"{section}.{clause}", [title]
            lines.append(line)
        _close(sections, kind, number, page.number, lines)
    # A section title with nothing under it is already part of its clauses.
    return [s for s in sections if s.kind != "section" or "\n" in s.text]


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


SPLITTERS = {
    "eu-regulation": split_eu_regulation,
    "numbered-clauses": split_numbered_clauses,
}
