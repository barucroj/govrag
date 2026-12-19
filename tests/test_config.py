"""Checks that EMBEDDING_DIM matches the vectors the Ollama embedding model returns.

The index stores vectors of a fixed size, so a mismatch would corrupt it silently.
This test calls the real local model. It skips when Ollama is not running.
"""

import ollama
import pytest

from govrag.config import EMBEDDING_DIM, EMBEDDING_MODEL


def test_embedding_dimension_matches_config():
    try:
        response = ollama.embed(model=EMBEDDING_MODEL, input="prueba de dimension")
    except ConnectionError:
        pytest.skip("Ollama is not running; start it to run this test.")

    actual_dim = len(response["embeddings"][0])

    assert actual_dim == EMBEDDING_DIM, (
        f"Embedding size mismatch for model '{EMBEDDING_MODEL}'.\n"
        f"  Configured (EMBEDDING_DIM in src/govrag/config.py): {EMBEDDING_DIM}\n"
        f"  Returned by Ollama: {actual_dim}\n"
        f"Change EMBEDDING_DIM to {actual_dim} in src/govrag/config.py "
        f"and rebuild the index, because stored vectors use the previous size."
    )
