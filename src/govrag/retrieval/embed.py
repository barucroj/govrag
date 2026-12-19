"""Turn text into embedding vectors with the local Ollama model."""

from collections.abc import Sequence

import numpy as np
import ollama

from govrag.config import EMBEDDING_DIM, EMBEDDING_MODEL

DEFAULT_BATCH_SIZE = 32


def embed_texts(
    texts: Sequence[str],
    model: str = EMBEDDING_MODEL,
    batch_size: int = DEFAULT_BATCH_SIZE,
) -> np.ndarray:
    """Return one float32 row per text, with unit length so dot product equals cosine similarity.

    Raises ValueError if the model returns vectors whose size differs from EMBEDDING_DIM.
    """
    if not texts:
        raise ValueError("embed_texts needs at least one text.")

    rows: list[np.ndarray] = []
    for start in range(0, len(texts), batch_size):
        batch = list(texts[start : start + batch_size])
        response = ollama.embed(model=model, input=batch)
        rows.extend(
            np.asarray(vector, dtype=np.float32) for vector in response["embeddings"]
        )

    vectors = np.stack(rows)
    if vectors.shape[1] != EMBEDDING_DIM:
        raise ValueError(
            f"Model '{model}' returned vectors of size {vectors.shape[1]}, but "
            f"EMBEDDING_DIM is {EMBEDDING_DIM}. Update EMBEDDING_DIM in "
            "src/govrag/config.py and rebuild the index."
        )
    return normalize(vectors)


def normalize(vectors: np.ndarray) -> np.ndarray:
    """Scale each row to unit length. Zero rows stay zero."""
    norms = np.linalg.norm(vectors, axis=1, keepdims=True)
    return np.divide(vectors, norms, out=np.zeros_like(vectors), where=norms > 0)
