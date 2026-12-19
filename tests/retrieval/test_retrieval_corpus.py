"""Retrieval checks on the real company corpus, using the real Ollama embedding model.

The tests skip when Ollama is not running or the company files are missing.
They check that the current policy wins over the superseded FAQ.
"""

from pathlib import Path

import ollama
import pytest

from govrag.config import EMBEDDING_MODEL
from govrag.retrieval.index import build_corpus_index, search

REPO_ROOT = Path(__file__).resolve().parents[2]
MANIFEST = REPO_ROOT / "data" / "documents.json"
RAW_DIR = REPO_ROOT / "data" / "raw"


@pytest.fixture(scope="module")
def corpus_index(tmp_path_factory):
    try:
        ollama.embed(model=EMBEDDING_MODEL, input="ping")
    except ConnectionError:
        pytest.skip("Ollama is not running; start it to run retrieval tests.")
    if not (RAW_DIR / "company" / "ai-faq.html").exists():
        pytest.skip("Company documents are not present in data/raw/company/.")
    return build_corpus_index(MANIFEST, RAW_DIR, tmp_path_factory.mktemp("index"))


def _texts(hits):
    return [hit.chunk.text for hit in hits]


def test_superseded_faq_is_excluded_from_default_results(corpus_index):
    hits = search(corpus_index, "How long are AI chat logs kept?", top_k=5)

    assert all(hit.chunk.status == "current" for hit in hits)
    assert not any("180 days" in text for text in _texts(hits))


def test_current_policy_retention_value_is_returned(corpus_index):
    hits = search(corpus_index, "How long are AI chat logs kept?", top_k=5)

    assert any("365 days" in text for text in _texts(hits))


def test_superseded_faq_value_exists_and_only_the_filter_hides_it(corpus_index):
    # Without the filter, the outdated answer does show up, so the filter is what protects the answer.
    hits = search(corpus_index, "How long are AI chat logs kept?", top_k=5, status=None)

    assert any("180 days" in text for text in _texts(hits))


def test_current_reporting_deadline_beats_superseded_one(corpus_index):
    hits = search(
        corpus_index,
        "How fast must I report exposure of restricted data to an AI tool?",
        top_k=5,
    )

    assert any("24 hours" in text for text in _texts(hits))
    assert not any("48 hours" in text for text in _texts(hits))
