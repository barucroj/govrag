import numpy as np
import pytest

from govrag.retrieval import saved_embeddings
from govrag.retrieval.saved_embeddings import (
    is_up_to_date,
    load_embedder,
    save_embeddings,
)
from tests.retrieval.fakes import axis_embedder


def test_saved_vectors_match_the_original_embedder(tmp_path):
    path = tmp_path / "saved.npz"
    save_embeddings(["one text", "another", "one text"], path, embedder=axis_embedder)

    vectors = load_embedder(path)(["another", "one text"])

    np.testing.assert_array_equal(vectors, axis_embedder(["another", "one text"]))


def test_unknown_text_fails_and_says_how_to_rebuild(tmp_path):
    path = tmp_path / "saved.npz"
    save_embeddings(["known"], path, embedder=axis_embedder)

    with pytest.raises(KeyError, match="Rebuild with"):
        load_embedder(path)(["known", "edited"])


def test_embeddings_from_another_model_are_rejected(tmp_path, monkeypatch):
    path = tmp_path / "saved.npz"
    save_embeddings(["known"], path, embedder=axis_embedder)
    monkeypatch.setattr(saved_embeddings, "EMBEDDING_MODEL", "other-model")

    with pytest.raises(ValueError, match="other-model"):
        load_embedder(path)


def test_file_is_outdated_when_a_text_or_the_model_changes(tmp_path, monkeypatch):
    path = tmp_path / "saved.npz"
    assert not is_up_to_date(["a", "b"], path)

    save_embeddings(["a", "b"], path, embedder=axis_embedder)
    assert is_up_to_date(["b", "a"], path)
    assert not is_up_to_date(["a", "edited"], path)
    assert not is_up_to_date(["a"], path)

    monkeypatch.setattr(saved_embeddings, "EMBEDDING_MODEL", "other-model")
    assert not is_up_to_date(["a", "b"], path)
