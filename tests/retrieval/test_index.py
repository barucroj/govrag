"""Unit tests for the local vector index. They use a fake embedder, so Ollama is not needed."""

import json
from dataclasses import replace

import numpy as np
import pytest

from govrag.config import EMBEDDING_DIM
from govrag.retrieval.embed import embed_texts
from govrag.retrieval.index import build_index, load_index, search
from tests.retrieval.fakes import axis_embedder as _axis_embedder
from tests.retrieval.fakes import built_index as _built_index
from tests.retrieval.fakes import make_chunk


def test_build_and_load_round_trip(tmp_path):
    built = _built_index(tmp_path)
    loaded = load_index(tmp_path)

    assert [chunk.chunk_id for chunk in loaded.chunks] == [
        chunk.chunk_id for chunk in built.chunks
    ]
    np.testing.assert_allclose(loaded.vectors, built.vectors)


def test_search_ranks_the_most_similar_chunk_first(tmp_path):
    index = _built_index(tmp_path)

    hits = search(index, "logs kept for 365 days", embedder=_axis_embedder)

    assert hits[0].chunk.chunk_id == "policy-0000"
    assert hits[0].score > hits[-1].score


def test_search_excludes_superseded_chunks_by_default(tmp_path):
    index = _built_index(tmp_path)

    hits = search(index, "logs are kept for days", top_k=5, embedder=_axis_embedder)

    assert all(hit.chunk.status == "current" for hit in hits)
    assert "faq-0000" not in [hit.chunk.chunk_id for hit in hits]


def test_search_with_status_none_includes_superseded_chunks(tmp_path):
    index = _built_index(tmp_path)

    hits = search(
        index, "logs are kept for days", top_k=5, status=None, embedder=_axis_embedder
    )

    assert "faq-0000" in [hit.chunk.chunk_id for hit in hits]


def test_search_rejects_unknown_status(tmp_path):
    index = _built_index(tmp_path)

    with pytest.raises(ValueError, match="Unknown status 'draft'"):
        search(index, "logs", status="draft", embedder=_axis_embedder)


def test_search_rejects_non_positive_top_k(tmp_path):
    index = _built_index(tmp_path)

    with pytest.raises(ValueError, match="top_k must be greater than 0"):
        search(index, "logs", top_k=0, embedder=_axis_embedder)


def test_load_index_reports_missing_files(tmp_path):
    with pytest.raises(
        FileNotFoundError,
        match="Rebuild it with: uv run python -m govrag.retrieval.index",
    ):
        load_index(tmp_path)


def test_load_index_rejects_a_different_vector_size(tmp_path):
    _built_index(tmp_path)
    info_path = tmp_path / "index.json"
    info = json.loads(info_path.read_text(encoding="utf-8"))
    info["dim"] = EMBEDDING_DIM + 1
    info_path.write_text(json.dumps(info), encoding="utf-8")

    with pytest.raises(ValueError, match="was built with model .* and size"):
        load_index(tmp_path)


def test_build_index_rejects_zero_chunks(tmp_path):
    with pytest.raises(ValueError, match="Cannot build an index from zero chunks"):
        build_index([], tmp_path, embedder=_axis_embedder)


def test_embed_texts_rejects_a_model_with_a_different_vector_size(monkeypatch):
    def fake_embed(model, input):
        return {"embeddings": [[0.1] * (EMBEDDING_DIM - 1) for _ in input]}

    monkeypatch.setattr("govrag.retrieval.embed.ollama.embed", fake_embed)

    with pytest.raises(ValueError, match="returned vectors of size"):
        embed_texts(["hello"])


def test_embed_texts_returns_unit_length_rows(monkeypatch):
    def fake_embed(model, input):
        return {"embeddings": [[3.0] + [0.0] * (EMBEDDING_DIM - 1) for _ in input]}

    monkeypatch.setattr("govrag.retrieval.embed.ollama.embed", fake_embed)

    vectors = embed_texts(["hello", "world"], batch_size=1)

    assert vectors.shape == (2, EMBEDDING_DIM)
    np.testing.assert_allclose(np.linalg.norm(vectors, axis=1), 1.0, rtol=1e-6)


def test_search_ranks_an_article_above_an_equally_similar_recital(tmp_path):
    chunks = [
        replace(make_chunk("act-0000", "logs kept 365 days"), kind="recital"),
        replace(make_chunk("act-0001", "logs kept 365 days"), kind="article"),
    ]
    index = build_index(chunks, tmp_path, embedder=_axis_embedder)

    hits = search(index, "logs kept 365 days", embedder=_axis_embedder)

    assert [hit.chunk.kind for hit in hits] == ["article", "recital"]
