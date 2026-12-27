"""Retrieval checks on the real company corpus, using the real Ollama embedding model.

The tests skip when Ollama is not running or the regulation texts are missing.
They check that the current policy wins over the superseded FAQ.
"""

from govrag.retrieval.index import search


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
