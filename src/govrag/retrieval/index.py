"""Local vector index: a NumPy matrix of embeddings plus the chunk metadata for each row.

Files written to the index folder:
    vectors.npy   float32 matrix, one unit-length row per chunk
    chunks.json   chunk metadata, in the same row order as vectors.npy
    index.json    embedding model, vector size and chunk count, to detect stale indexes
"""

import json
from collections.abc import Callable, Sequence
from dataclasses import asdict, dataclass
from pathlib import Path

import numpy as np

from govrag.config import EMBEDDING_DIM, EMBEDDING_MODEL, RECITAL_WEIGHT
from govrag.ingest.chunk import Chunk, chunk_document
from govrag.ingest.manifest import VALID_STATUSES, load_manifest
from govrag.retrieval.embed import embed_texts

Embedder = Callable[[Sequence[str]], np.ndarray]

VECTORS_FILE = "vectors.npy"
CHUNKS_FILE = "chunks.json"
INDEX_FILE = "index.json"


@dataclass(frozen=True)
class SearchHit:
    score: float
    chunk: Chunk


@dataclass(frozen=True)
class VectorIndex:
    vectors: np.ndarray
    chunks: list[Chunk]


def build_index(
    chunks: Sequence[Chunk],
    out_dir: Path,
    embedder: Embedder = embed_texts,
) -> VectorIndex:
    """Embed every chunk and write the index files to `out_dir`."""
    if not chunks:
        raise ValueError("Cannot build an index from zero chunks.")

    vectors = embedder([chunk.text for chunk in chunks])
    if vectors.shape != (len(chunks), EMBEDDING_DIM):
        raise ValueError(
            f"Expected embeddings of shape ({len(chunks)}, {EMBEDDING_DIM}), "
            f"got {vectors.shape}. Check EMBEDDING_DIM in src/govrag/config.py."
        )

    out_dir.mkdir(parents=True, exist_ok=True)
    np.save(out_dir / VECTORS_FILE, vectors)
    (out_dir / CHUNKS_FILE).write_text(
        json.dumps([asdict(chunk) for chunk in chunks], ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    (out_dir / INDEX_FILE).write_text(
        json.dumps(
            {"model": EMBEDDING_MODEL, "dim": EMBEDDING_DIM, "count": len(chunks)},
            indent=2,
        ),
        encoding="utf-8",
    )
    return VectorIndex(vectors=vectors, chunks=list(chunks))


def load_index(index_dir: Path) -> VectorIndex:
    """Load an index written by build_index.

    Raises FileNotFoundError if the index was never built, and ValueError if its
    vector size or model no longer matches the configuration.
    """
    missing = [
        name
        for name in (VECTORS_FILE, CHUNKS_FILE, INDEX_FILE)
        if not (index_dir / name).exists()
    ]
    if missing:
        raise FileNotFoundError(
            f"Index in {index_dir} is incomplete (missing {', '.join(missing)}). "
            "Rebuild it with: uv run python -m govrag.retrieval.index"
        )

    info = json.loads((index_dir / INDEX_FILE).read_text(encoding="utf-8"))
    if info["dim"] != EMBEDDING_DIM or info["model"] != EMBEDDING_MODEL:
        raise ValueError(
            f"Index in {index_dir} was built with model '{info['model']}' and size "
            f"{info['dim']}, but the configuration uses '{EMBEDDING_MODEL}' and "
            f"{EMBEDDING_DIM}. Rebuild the index with: uv run python -m govrag.retrieval.index"
        )

    vectors = np.load(index_dir / VECTORS_FILE)
    chunks = [
        Chunk(**item)
        for item in json.loads((index_dir / CHUNKS_FILE).read_text(encoding="utf-8"))
    ]
    if vectors.shape[0] != len(chunks) or vectors.shape[0] != info["count"]:
        raise ValueError(
            f"Index in {index_dir} is inconsistent: {vectors.shape[0]} vectors, "
            f"{len(chunks)} chunks, {info['count']} recorded. Rebuild it."
        )
    return VectorIndex(vectors=vectors, chunks=chunks)


def search(
    index: VectorIndex,
    question: str,
    top_k: int = 5,
    status: str | None = "current",
    embedder: Embedder = embed_texts,
) -> list[SearchHit]:
    """Return the `top_k` most similar chunks to `question`, best first.

    `status` keeps only chunks with that status (default: "current", so superseded
    documents are excluded). Pass None to search all statuses.
    """
    if top_k <= 0:
        raise ValueError(f"top_k must be greater than 0, got {top_k}.")
    if status is not None and status not in VALID_STATUSES:
        raise ValueError(
            f"Unknown status '{status}'. Valid statuses: {', '.join(VALID_STATUSES)}, or None."
        )

    query = embedder([question])[0]
    weights = [RECITAL_WEIGHT if c.kind == "recital" else 1.0 for c in index.chunks]
    scores = (index.vectors @ query) * np.array(weights, dtype=np.float32)

    candidates = [
        row
        for row, chunk in enumerate(index.chunks)
        if status is None or chunk.status == status
    ]
    ranked = sorted(candidates, key=lambda row: scores[row], reverse=True)[:top_k]
    return [
        SearchHit(score=float(scores[row]), chunk=index.chunks[row]) for row in ranked
    ]


def build_corpus_index(
    manifest_path: Path, raw_dir: Path, out_dir: Path
) -> VectorIndex:
    """Chunk every file listed in the manifest and build the index from them."""
    manifest = load_manifest(manifest_path)
    chunks: list[Chunk] = []
    for meta in manifest.values():
        path = raw_dir / meta.file
        if not path.exists():
            raise FileNotFoundError(
                f"Manifest lists '{meta.doc_id}' but {path} does not exist. "
                "Add the file or remove the entry from the manifest."
            )
        chunks.extend(chunk_document(path, meta))
    return build_index(chunks, out_dir)


def main() -> None:
    root = Path(__file__).resolve().parents[3]
    index = build_corpus_index(
        manifest_path=root / "data" / "documents.json",
        raw_dir=root / "data" / "raw",
        out_dir=root / "data" / "index",
    )
    print(f"Built index with {len(index.chunks)} chunks in data/index/")


if __name__ == "__main__":
    main()
