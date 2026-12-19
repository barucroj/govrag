"""Fake chunks, embedder and index shared by the retrieval tests. No Ollama needed."""

import zlib

import numpy as np

from govrag.config import EMBEDDING_DIM
from govrag.ingest.chunk import Chunk
from govrag.retrieval.index import build_index


def make_chunk(chunk_id, text, status="current"):
    return Chunk(
        chunk_id=chunk_id,
        doc_id=chunk_id.rsplit("-", 1)[0],
        version="1.0",
        status=status,
        source="test",
        page=None,
        text=text,
    )


def axis_embedder(texts):
    """Map each word to a fixed axis, so word overlap decides similarity. Deterministic across calls."""
    rows = []
    for text in texts:
        row = np.zeros(EMBEDDING_DIM, dtype=np.float32)
        for word in text.lower().split():
            row[zlib.crc32(word.encode("utf-8")) % EMBEDDING_DIM] = 1.0
        rows.append(row)
    matrix = np.stack(rows)
    return matrix / np.linalg.norm(matrix, axis=1, keepdims=True)


def built_index(tmp_path):
    chunks = [
        make_chunk("policy-0000", "logs are kept for 365 days"),
        make_chunk("faq-0000", "logs are kept for 180 days", status="superseded"),
        make_chunk("policy-0001", "reports are due within 24 hours"),
    ]
    return build_index(chunks, tmp_path, embedder=axis_embedder)
