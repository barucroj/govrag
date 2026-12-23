"""Tests for text extraction from each supported file format."""

import docx
import pytest

from govrag.ingest.extract import Page, extract_pages, thin_pages


def test_markdown_is_read_as_is(tmp_path):
    path = tmp_path / "policy.md"
    path.write_text("# Policy\n\n1.1 Purpose. Protect data.\n", encoding="utf-8")

    pages = extract_pages(path)

    assert len(pages) == 1
    assert pages[0].number is None
    assert "1.1 Purpose. Protect data." in pages[0].text


def test_csv_rows_keep_column_names(tmp_path):
    path = tmp_path / "register.csv"
    path.write_text(
        "tool_id,tool_name,status\nAI-001,MeridianChat Enterprise,Approved\n",
        encoding="utf-8",
    )

    text = extract_pages(path)[0].text

    assert (
        text == "tool_id: AI-001; tool_name: MeridianChat Enterprise; status: Approved"
    )


def test_html_drops_navigation_scripts_and_cookie_banner(tmp_path):
    path = tmp_path / "faq.html"
    path.write_text(
        """<!DOCTYPE html>
<html><head><title>Employee FAQ</title>
<script>window.track = 1;</script></head>
<body>
<nav><a href="/">Home</a></nav>
<div class="cookie-banner">Accept all cookies.</div>
<h1>Employee FAQ</h1>
<p>Logs are kept for 180 days.</p>
<footer>Contact us.</footer>
</body></html>""",
        encoding="utf-8",
    )

    text = extract_pages(path)[0].text

    assert "Logs are kept for 180 days." in text
    assert "Employee FAQ" in text
    for boilerplate in ("Home", "Accept all cookies", "window.track", "Contact us"):
        assert boilerplate not in text, f"Boilerplate '{boilerplate}' was not removed"


def test_docx_keeps_paragraphs_and_tables_in_order(tmp_path):
    path = tmp_path / "procedure.docx"
    document = docx.Document()
    document.add_paragraph("1. Purpose")
    table = document.add_table(rows=2, cols=2)
    table.cell(0, 0).text = "Severity"
    table.cell(0, 1).text = "Deadline"
    table.cell(1, 0).text = "High"
    table.cell(1, 1).text = "24 hours"
    document.add_paragraph("2. Reporting")
    document.save(path)

    text = extract_pages(path)[0].text

    assert text.splitlines() == [
        "1. Purpose",
        "Severity | Deadline",
        "High | 24 hours",
        "2. Reporting",
    ]


def test_unsupported_extension_lists_supported_types(tmp_path):
    path = tmp_path / "notes.txt"
    path.write_text("hello", encoding="utf-8")

    with pytest.raises(
        ValueError, match=r"Unsupported file type '\.txt'.*Supported types:"
    ):
        extract_pages(path)


def test_empty_file_raises_clear_error(tmp_path):
    path = tmp_path / "empty.md"
    path.write_text("   \n", encoding="utf-8")

    with pytest.raises(ValueError, match="No text could be extracted from"):
        extract_pages(path)


def test_thin_pages_reports_only_numbered_pages_with_little_text():
    pages = [Page(1, "x" * 80), Page(2, "  "), Page(None, "")]

    assert thin_pages(pages) == [2]
