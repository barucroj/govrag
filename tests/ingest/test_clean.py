"""Tests for removing repeated headers and footers and normalizing whitespace."""

from govrag.ingest.clean import normalize_whitespace, remove_repeated_lines
from govrag.ingest.extract import Page


def _page(number, *lines):
    return Page(number=number, text="\n".join(lines))


def test_repeated_header_and_numbered_footer_are_removed():
    pages = [
        _page(1, "Policy v1.0", "Page 1 Internal use only", "1. Purpose", "Body one."),
        _page(
            2,
            "Policy v1.0",
            "Page 2 Internal use only",
            "2. Approved tools",
            "Body two.",
        ),
        _page(
            3, "Policy v1.0", "Page 3 Internal use only", "3. Training", "Body three."
        ),
    ]

    cleaned = remove_repeated_lines(pages)

    assert [page.text for page in cleaned] == [
        "1. Purpose\nBody one.",
        "2. Approved tools\nBody two.",
        "3. Training\nBody three.",
    ]


def test_line_on_a_single_page_is_kept():
    pages = [
        _page(1, "Unique heading", "Only here"),
        _page(2, "Another heading", "Other text"),
        _page(3, "Third heading", "Other text"),
    ]

    cleaned = remove_repeated_lines(pages)

    assert "Only here" in cleaned[0].text
    assert "Other text" not in cleaned[1].text  # repeated on 2 of 3 pages: removed


def test_single_page_document_is_unchanged():
    pages = [_page(1, "Header", "Body")]

    assert remove_repeated_lines(pages) == pages


def test_long_repeated_line_is_kept_because_it_is_body_text():
    long_line = "x" * 150
    pages = [_page(1, long_line, "a"), _page(2, long_line, "b")]

    cleaned = remove_repeated_lines(pages)

    assert all(long_line in page.text for page in cleaned)


def test_normalize_whitespace_collapses_spaces_and_blank_lines():
    text = "  First   line  \n\n\n\nSecond\tline  \n"

    assert normalize_whitespace(text) == "First line\n\nSecond line"


def test_numbered_headings_in_the_body_are_kept():
    body = "\n".join(f"text {word}" for word in ("a", "b", "c", "d"))
    pages = [
        Page(n, f"Journal\n{body} {n}x\nArticle {n}\n{n}y {body}\nPage {n}")
        for n in range(1, 5)
    ]

    cleaned = remove_repeated_lines(pages)

    assert all(f"Article {page.number}" in page.text for page in cleaned)
    assert not any("Journal" in page.text for page in cleaned)
