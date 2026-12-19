"""Integration checks on the real company corpus.

These tests read files from data/raw/company/. Those files are not tracked in git,
so the tests skip when they are missing.
"""

from pathlib import Path

import pytest

from govrag.ingest.chunk import chunk_document
from govrag.ingest.manifest import load_manifest

REPO_ROOT = Path(__file__).resolve().parents[2]
RAW_DIR = REPO_ROOT / "data" / "raw"
MANIFEST_PATH = REPO_ROOT / "data" / "documents.json"


def _company_manifest():
    manifest = load_manifest(MANIFEST_PATH)
    return {
        doc_id: meta
        for doc_id, meta in manifest.items()
        if meta.file.startswith("company/")
    }


def _chunks_for(doc_id):
    meta = _company_manifest()[doc_id]
    path = RAW_DIR / meta.file
    if not path.exists():
        pytest.skip(f"Company document not present: {path}")
    return chunk_document(path, meta)


def test_manifest_lists_all_six_company_documents():
    assert len(_company_manifest()) == 6


def test_every_company_document_produces_chunks_with_metadata():
    for doc_id in _company_manifest():
        chunks = _chunks_for(doc_id)
        assert chunks, f"No chunks produced for {doc_id}"
        assert all(chunk.doc_id == doc_id for chunk in chunks)
        assert all(chunk.status in ("current", "superseded") for chunk in chunks)


def test_pdf_running_header_and_footer_are_removed():
    chunks = _chunks_for("ai-usage-policy-pdf")
    text = "\n".join(chunk.text for chunk in chunks)

    assert "Internal use only" not in text
    assert "Generative AI Usage Policy v1.0" not in text
    assert "1.1 Purpose." in text  # body text survives


def test_superseded_faq_is_marked_and_free_of_boilerplate():
    chunks = _chunks_for("ai-faq")
    text = "\n".join(chunk.text for chunk in chunks)

    assert all(chunk.status == "superseded" for chunk in chunks)
    assert "Accept all cookies" not in text
    assert "Privacy" not in text
    assert "180 days" in text
