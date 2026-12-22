"""Extract plain text from PDF, DOCX, HTML, CSV and Markdown files."""

import csv
import logging
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

import docx
from bs4 import BeautifulSoup
from docx.oxml.ns import qn
from docx.table import Table
from docx.text.paragraph import Paragraph
from pypdf import PdfReader

logger = logging.getLogger(__name__)

# A PDF page with fewer characters than this is reported: it may have lost text.
MIN_PAGE_CHARS = 50


@dataclass(frozen=True)
class Page:
    """Text of one page, or of a whole file when the format has no pages.

    `number` is None for formats without pages (DOCX, HTML, CSV, Markdown).
    """

    number: int | None
    text: str


def extract_pages(path: Path) -> list[Page]:
    """Return the text of `path`, one Page per PDF page or one Page for other formats."""
    suffix = path.suffix.lower()
    extractor = _EXTRACTORS.get(suffix)
    if extractor is None:
        supported = ", ".join(sorted(_EXTRACTORS))
        raise ValueError(
            f"Unsupported file type '{suffix}' for {path}. Supported types: {supported}."
        )

    pages = extractor(path)
    if not any(page.text.strip() for page in pages):
        raise ValueError(
            f"No text could be extracted from {path}. If it is a scanned PDF, "
            "it needs OCR, which this project does not support yet."
        )

    thin = thin_pages(pages)
    if thin:
        logger.warning("%s: little or no text on page(s) %s", path.name, thin)
    return pages


def thin_pages(pages: list[Page], min_chars: int = MIN_PAGE_CHARS) -> list[int]:
    """Return the numbers of the pages whose text is shorter than `min_chars`."""
    return [
        page.number
        for page in pages
        if page.number is not None and len(page.text.strip()) < min_chars
    ]


def _extract_pdf(path: Path) -> list[Page]:
    reader = PdfReader(path)
    return [
        Page(number=index, text=page.extract_text() or "")
        for index, page in enumerate(reader.pages, start=1)
    ]


def _extract_docx(path: Path) -> list[Page]:
    """Read paragraphs and tables in document order. Table rows become 'cell | cell' lines."""
    document = docx.Document(path)
    blocks: list[str] = []
    for child in document.element.body.iterchildren():
        if child.tag == qn("w:p"):
            blocks.append(Paragraph(child, document).text)
        elif child.tag == qn("w:tbl"):
            table = Table(child, document)
            for row in table.rows:
                blocks.append(" | ".join(cell.text.strip() for cell in row.cells))
    return [Page(number=None, text="\n".join(blocks))]


def _extract_html(path: Path) -> list[Page]:
    """Keep the visible text and drop the head, navigation, scripts, styles, footers and cookie banners."""
    soup = BeautifulSoup(path.read_text(encoding="utf-8"), "html.parser")
    for element in soup(["head", "script", "style", "nav", "footer"]):
        element.decompose()
    for element in soup.select(".cookie-banner"):
        element.decompose()

    lines = [line.strip() for line in soup.get_text("\n").splitlines()]
    return [Page(number=None, text="\n".join(line for line in lines if line))]


def _extract_csv(path: Path) -> list[Page]:
    """Turn each row into one 'column: value; column: value' line, so the header names stay with the data."""
    with path.open(encoding="utf-8", newline="") as handle:
        rows = [
            "; ".join(f"{column}: {value}" for column, value in row.items())
            for row in csv.DictReader(handle)
        ]
    return [Page(number=None, text="\n".join(rows))]


def _extract_markdown(path: Path) -> list[Page]:
    return [Page(number=None, text=path.read_text(encoding="utf-8"))]


_EXTRACTORS: dict[str, Callable[[Path], list[Page]]] = {
    ".pdf": _extract_pdf,
    ".docx": _extract_docx,
    ".html": _extract_html,
    ".csv": _extract_csv,
    ".md": _extract_markdown,
}
