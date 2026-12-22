"""Split extracted pages into chunks that carry document metadata for citations."""

from dataclasses import dataclass
from pathlib import Path

from govrag.ingest.clean import normalize_whitespace, remove_repeated_lines
from govrag.ingest.extract import extract_pages
from govrag.ingest.manifest import DocumentMeta
from govrag.ingest.structure import SPLITTERS, Section

DEFAULT_MAX_CHARS = 800


@dataclass(frozen=True)
class Chunk:
    chunk_id: str
    doc_id: str
    version: str
    status: str
    source: str
    page: int | None
    text: str
    kind: str | None = None  # "recital", "article", "annex", "section" or "clause"
    number: str | None = None


def chunk_document(
    path: Path, meta: DocumentMeta, max_chars: int = DEFAULT_MAX_CHARS
) -> list[Chunk]:
    """Extract, clean and chunk one file.

    Chunks never cross a page boundary, nor an article or clause boundary when the
    manifest declares the document's structure.
    """
    if max_chars <= 0:
        raise ValueError(f"max_chars must be greater than 0, got {max_chars}.")

    pages = remove_repeated_lines(extract_pages(path))
    if meta.structure is not None:
        sections = SPLITTERS[meta.structure](pages)
    else:
        sections = [Section(None, None, page.number, page.text) for page in pages]

    chunks: list[Chunk] = []
    heading, owner = "", None
    for section in sections:
        section_text = normalize_whitespace(section.text)
        if section.kind == "article" and section.number != owner:
            # "Article 100" and its title, repeated in every chunk of the article:
            # a paragraph alone does not say whom or what it applies to.
            heading, owner = "\n".join(section_text.splitlines()[:2]), section.number
        for text in _pack_lines(section_text, max_chars):
            if section.kind == "article" and not text.startswith(heading):
                text = f"{heading}\n{text}"
            chunks.append(
                Chunk(
                    chunk_id=f"{meta.doc_id}-{len(chunks):04d}",
                    doc_id=meta.doc_id,
                    version=meta.version,
                    status=meta.status,
                    source=meta.source,
                    page=section.page,
                    text=text,
                    kind=section.kind,
                    number=section.number,
                )
            )
    if not chunks:
        raise ValueError(f"No chunks were produced for {path} after cleaning.")
    return chunks


def _pack_lines(text: str, max_chars: int) -> list[str]:
    """Group whole lines into blocks of at most max_chars characters.

    A single line longer than max_chars becomes its own block, so no sentence is cut.
    """
    blocks: list[str] = []
    current: list[str] = []
    current_length = 0
    for line in text.splitlines():
        if not line:
            continue
        added_length = len(line) + (1 if current else 0)
        if current and current_length + added_length > max_chars:
            blocks.append("\n".join(current))
            current, current_length = [], 0
            added_length = len(line)
        current.append(line)
        current_length += added_length
    if current:
        blocks.append("\n".join(current))
    return blocks
