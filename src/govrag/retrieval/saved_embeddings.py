"""Saved embeddings, so the retrieval evaluation can run in CI without Ollama.

The file holds one vector per text, for the chunks of the tracked documents and the
evaluation questions. Chunks are still cut from the real files on every run: if a
document, the chunking or a question changes, its text is not in the file and the
evaluation fails until the embeddings are rebuilt:

    uv run python -m govrag.retrieval.saved_embeddings

The pre-commit hook does this with --if-changed, which only compares texts and the
model name. After changing how embed.py builds a vector, run the command without it.
"""

import argparse
import hashlib
from collections.abc import Sequence
from pathlib import Path

import numpy as np

from govrag.config import EMBEDDING_MODEL
from govrag.ingest.chunk import Chunk, chunk_document
from govrag.ingest.manifest import load_manifest
from govrag.retrieval.embed import embed_texts
from govrag.retrieval.index import Embedder
from govrag.retrieval.metrics import EvalCase, load_cases

REPO_ROOT = Path(__file__).resolve().parents[3]
EMBEDDINGS_FILE = REPO_ROOT / "evals" / "ci_embeddings.npz"
QUESTION_FILES = ("questions", "privacy_questions")
TRACKED_FOLDERS = ("company/", "reference/")  # the regulation texts are not in git
REBUILD = "Rebuild with: uv run python -m govrag.retrieval.saved_embeddings"


def tracked_chunks() -> list[Chunk]:
    """Chunk the manifest documents that are tracked in git."""
    chunks: list[Chunk] = []
    for meta in load_manifest(REPO_ROOT / "data" / "documents.json").values():
        if meta.file.startswith(TRACKED_FOLDERS):
            chunks.extend(chunk_document(REPO_ROOT / "data" / "raw" / meta.file, meta))
    return chunks


def tracked_cases(chunks: Sequence[Chunk]) -> list[EvalCase]:
    """Return the answerable questions whose accepted documents include a tracked one."""
    doc_ids = {chunk.doc_id for chunk in chunks}
    return [
        case
        for name in QUESTION_FILES
        for case in load_cases(REPO_ROOT / "evals" / f"{name}.jsonl")
        if case.expected is not None
        and any(doc_id.startswith(case.docs) for doc_id in doc_ids)
    ]


def save_embeddings(
    texts: Sequence[str], path: Path, embedder: Embedder = embed_texts
) -> None:
    """Embed each distinct text and write the vectors with their keys."""
    unique = sorted(set(texts))
    np.savez_compressed(
        path,
        model=np.array(EMBEDDING_MODEL),
        keys=np.array([_key(text) for text in unique]),
        vectors=embedder(unique),
    )


def is_up_to_date(texts: Sequence[str], path: Path) -> bool:
    """True when the file holds exactly these texts, embedded with the current model."""
    if not path.exists():
        return False
    with np.load(path) as data:
        return str(data["model"]) == EMBEDDING_MODEL and set(data["keys"].tolist()) == {
            _key(text) for text in texts
        }


def load_embedder(path: Path) -> Embedder:
    """Return an embedder that only looks up saved vectors.

    Raises ValueError if the file was made with another model, and the embedder
    raises KeyError for a text that was never saved.
    """
    with np.load(path) as data:
        if str(data["model"]) != EMBEDDING_MODEL:
            raise ValueError(
                f"{path.name} was built with '{data['model']}', but the configuration "
                f"uses '{EMBEDDING_MODEL}'. {REBUILD}"
            )
        saved = dict(zip(data["keys"].tolist(), data["vectors"], strict=True))

    def embedder(texts: Sequence[str]) -> np.ndarray:
        missing = [text for text in texts if _key(text) not in saved]
        if missing:
            raise KeyError(
                f"{len(missing)} text(s) have no saved embedding, for example "
                f"{missing[0][:80]!r}. {REBUILD}"
            )
        return np.stack([saved[_key(text)] for text in texts])

    return embedder


def _key(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def main() -> None:
    parser = argparse.ArgumentParser(description="Rebuild the embeddings used in CI.")
    parser.add_argument(
        "--if-changed", action="store_true", help="do nothing when no text changed"
    )
    args = parser.parse_args()

    chunks = tracked_chunks()
    cases = tracked_cases(chunks)
    texts = [chunk.text for chunk in chunks] + [case.question for case in cases]
    if args.if_changed and is_up_to_date(texts, EMBEDDINGS_FILE):
        return
    save_embeddings(texts, EMBEDDINGS_FILE)
    print(f"Saved {len(chunks)} chunks and {len(cases)} questions to {EMBEDDINGS_FILE}")


if __name__ == "__main__":
    main()
