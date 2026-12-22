"""Shared fixtures. The corpus index is built once per test session."""

from pathlib import Path

import ollama
import pytest

from govrag.config import EMBEDDING_MODEL
from govrag.ingest.manifest import load_manifest
from govrag.retrieval.index import build_corpus_index

REPO_ROOT = Path(__file__).resolve().parents[1]
MANIFEST = REPO_ROOT / "data" / "documents.json"
RAW_DIR = REPO_ROOT / "data" / "raw"


@pytest.fixture(scope="session")
def corpus_index(tmp_path_factory):
    """Index the real corpus. Skips when Ollama or a source file is missing."""
    absent = [
        meta.file
        for meta in load_manifest(MANIFEST).values()
        if not (RAW_DIR / meta.file).exists()
    ]
    if absent:
        pytest.skip(f"Documents not present in data/raw/: {', '.join(absent)}")
    try:
        ollama.embed(model=EMBEDDING_MODEL, input="ping")
    except ConnectionError:
        pytest.skip("Ollama is not running.")
    return build_corpus_index(MANIFEST, RAW_DIR, tmp_path_factory.mktemp("index"))
