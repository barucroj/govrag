"""Tests for splitting an EU regulation into recitals, articles and annexes."""

from govrag.ingest.extract import Page
from govrag.ingest.structure import split_eu_regulation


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
