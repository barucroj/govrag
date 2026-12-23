"""Tests for splitting an EU regulation into recitals, articles and annexes."""

from govrag.ingest.extract import Page
from govrag.ingest.structure import split_eu_regulation, split_numbered_clauses


def test_sections_carry_kind_number_and_page():
    pages = [
        Page(1, "Whereas:\n(1) First reason.\n(7) A footnote.\n(2) Second reason."),
        Page(2, "HAVE ADOPTED THIS REGULATION:\nArticle 1\nScope\nArticle 6 applies."),
        Page(3, "Still article one.\nArticle 2\nTerms\nANNEX I\nList"),
    ]

    sections = split_eu_regulation(pages)

    assert [(s.kind, s.number, s.page) for s in sections if s.kind] == [
        ("recital", "1", 1),
        ("recital", "2", 1),
        ("article", "1", 2),
        ("article", "1", 3),
        ("article", "2", 3),
        ("annex", "I", 3),
    ]
    assert "(7) A footnote." in sections[1].text


def test_clauses_carry_their_number_and_section_title():
    pages = [
        Page(1, "Policy\n1. Logging\n1.1 Retention. Kept for\n365 days.\n1.2 Content."),
        Page(2, "2. Incidents\nReport them.\n60 to 79 Conditional\n9.9 is a figure"),
    ]

    sections = split_numbered_clauses(pages)

    assert [(s.kind, s.number, s.page, s.text) for s in sections] == [
        (None, None, 1, "Policy"),
        ("clause", "1.1", 1, "1. Logging\n1.1 Retention. Kept for\n365 days."),
        ("clause", "1.2", 1, "1. Logging\n1.2 Content."),
        (
            "section",
            "2",
            2,
            "2. Incidents\nReport them.\n60 to 79 Conditional\n9.9 is a figure",
        ),
    ]


def test_markdown_headings_and_bold_clauses_are_recognized():
    pages = [Page(None, "# Title\n---\n## 1. Scope\n\n**1.1 Who.** Everyone.")]

    sections = split_numbered_clauses(pages)

    assert [(s.kind, s.number) for s in sections] == [(None, None), ("clause", "1.1")]
    assert "---" not in sections[1].text
