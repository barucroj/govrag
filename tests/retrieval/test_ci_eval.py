"""Retrieval evaluation on the tracked documents, with saved embeddings.

It needs neither Ollama nor the regulation texts, so it runs on every push and never
skips. The corpus is small, so it catches regressions but is not the project's score:
that one comes from test_retrieval_eval.py, on the full corpus.
"""

import pytest

from govrag.retrieval.index import build_index
from govrag.retrieval.metrics import run_case, summarize
from govrag.retrieval.saved_embeddings import (
    EMBEDDINGS_FILE,
    load_embedder,
    tracked_cases,
    tracked_chunks,
)

TOP_K = 3
MIN_HIT_RATE = 0.95
MIN_MRR = 0.85


@pytest.fixture(scope="module")
def results(tmp_path_factory):
    embedder = load_embedder(EMBEDDINGS_FILE)
    chunks = tracked_chunks()
    index = build_index(chunks, tmp_path_factory.mktemp("index"), embedder=embedder)
    return [run_case(index, case, embedder=embedder) for case in tracked_cases(chunks)]


def test_retrieval_does_not_regress(results):
    summary = summarize(results, top_k=TOP_K)
    misses = [r.case.case_id for r in results if r.rank is None or r.rank > TOP_K]
    print(
        f"\n{summary.answerable} questions  hit rate @{TOP_K}: {summary.hit_rate:.1%}  "
        f"MRR: {summary.mean_reciprocal_rank:.3f}  misses: {misses}"
    )

    assert summary.hit_rate >= MIN_HIT_RATE, f"Missed: {misses}"
    assert summary.mean_reciprocal_rank >= MIN_MRR


def test_superseded_documents_are_never_returned(results):
    assert all(hit.chunk.status == "current" for r in results for hit in r.hits)
