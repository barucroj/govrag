"""Tests for chunking documents with citation metadata."""

import json
from dataclasses import replace

import pytest

from govrag.ingest.chunk import chunk_document
from govrag.ingest.manifest import DocumentMeta, load_manifest


def _meta(status="current"):
    return DocumentMeta(
        doc_id="policy",
        file="policy.md",
        version="1.0",
        status=status,
        source="Test policy",
    )


def test_chunks_carry_document_metadata(tmp_path):
    path = tmp_path / "policy.md"
    path.write_text(
        "1.1 Purpose. Protect data.\n\n2.1 Scope. Everyone.", encoding="utf-8"
    )

    chunks = chunk_document(path, _meta(status="superseded"))

    assert len(chunks) == 1
    chunk = chunks[0]
    assert chunk.chunk_id == "policy-0000"
    assert chunk.doc_id == "policy"
    assert chunk.version == "1.0"
    assert chunk.status == "superseded"
    assert chunk.source == "Test policy"
    assert chunk.page is None


def test_lines_are_packed_up_to_max_chars(tmp_path):
    path = tmp_path / "policy.md"
    lines = [f"Clause {number}: " + "word " * 10 for number in range(1, 7)]
    path.write_text("\n".join(lines), encoding="utf-8")

    chunks = chunk_document(path, _meta(), max_chars=200)

    assert len(chunks) > 1
    assert all(len(chunk.text) <= 200 for chunk in chunks)
    assert "\n".join(chunk.text for chunk in chunks).split("\n") == [
        line.strip() for line in lines
    ]


def test_long_line_is_kept_whole(tmp_path):
    path = tmp_path / "policy.md"
    long_line = "word " * 300
    path.write_text(long_line, encoding="utf-8")

    chunks = chunk_document(path, _meta(), max_chars=50)

    assert len(chunks) == 1
    assert chunks[0].text == long_line.strip()


def test_chunks_do_not_cross_pdf_pages(monkeypatch, tmp_path):
    from govrag.ingest import chunk as chunk_module
    from govrag.ingest.extract import Page

    pages = [Page(number=1, text="Page one text"), Page(number=2, text="Page two text")]
    monkeypatch.setattr(chunk_module, "extract_pages", lambda _path: pages)

    chunks = chunk_document(tmp_path / "fake.pdf", _meta(), max_chars=800)

    assert [(chunk.page, chunk.text) for chunk in chunks] == [
        (1, "Page one text"),
        (2, "Page two text"),
    ]


def test_non_positive_max_chars_is_rejected(tmp_path):
    path = tmp_path / "policy.md"
    path.write_text("text", encoding="utf-8")

    with pytest.raises(ValueError, match="max_chars must be greater than 0"):
        chunk_document(path, _meta(), max_chars=0)


def test_manifest_loads_entries(tmp_path):
    manifest_path = tmp_path / "documents.json"
    manifest_path.write_text(
        json.dumps(
            [
                {
                    "doc_id": "policy",
                    "file": "policy.md",
                    "version": "1.0",
                    "status": "current",
                    "source": "Test policy",
                }
            ]
        ),
        encoding="utf-8",
    )

    manifest = load_manifest(manifest_path)

    assert manifest["policy"].status == "current"
    assert manifest["policy"].file == "policy.md"


def test_manifest_rejects_invalid_status(tmp_path):
    manifest_path = tmp_path / "documents.json"
    manifest_path.write_text(
        json.dumps(
            [
                {
                    "doc_id": "policy",
                    "file": "policy.md",
                    "version": "1.0",
                    "status": "draft",
                    "source": "Test policy",
                }
            ]
        ),
        encoding="utf-8",
    )

    with pytest.raises(
        ValueError, match="has status 'draft'.*Valid statuses: current, superseded"
    ):
        load_manifest(manifest_path)


def test_manifest_names_missing_fields(tmp_path):
    manifest_path = tmp_path / "documents.json"
    manifest_path.write_text(json.dumps([{"doc_id": "policy"}]), encoding="utf-8")

    with pytest.raises(
        ValueError, match="missing fields: file, version, status, source"
    ):
        load_manifest(manifest_path)


def test_manifest_rejects_duplicate_doc_ids(tmp_path):
    entry = {
        "doc_id": "policy",
        "file": "policy.md",
        "version": "1.0",
        "status": "current",
        "source": "Test policy",
    }
    manifest_path = tmp_path / "documents.json"
    manifest_path.write_text(json.dumps([entry, entry]), encoding="utf-8")

    with pytest.raises(ValueError, match="Duplicate doc_id 'policy'"):
        load_manifest(manifest_path)


def test_every_chunk_of_an_article_carries_its_title(monkeypatch, tmp_path):
    from govrag.ingest import chunk as chunk_module
    from govrag.ingest.extract import Page

    pages = [
        Page(1, "HAVE ADOPTED THIS REGULATION:\nArticle 1\nFines on banks\n1. First."),
        Page(2, "2. Up to EUR 100.\nArticle 2\nScope\nAll."),
    ]
    monkeypatch.setattr(chunk_module, "extract_pages", lambda _path: pages)
    # These pages are so short that their headings look like running headers.
    monkeypatch.setattr(chunk_module, "remove_repeated_lines", lambda pages: pages)

    chunks = chunk_document(
        tmp_path / "law.pdf", replace(_meta(), structure="eu-regulation")
    )

    assert [(c.number, c.text) for c in chunks if c.kind == "article"] == [
        ("1", "Article 1\nFines on banks\n1. First."),
        ("1", "Article 1\nFines on banks\n2. Up to EUR 100."),
        ("2", "Article 2\nScope\nAll."),
    ]
