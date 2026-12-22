"""Run the 30 retrieval evaluation questions against the real corpus and save the results.

Each run writes evals/<YYYY-MM-DD>/ (index.html, results.json, one Markdown file per
question) and rebuilds evals/index.html. Running again on the same day replaces that
day's folder. Requires Ollama and the company documents; the test skips when either is missing.
"""

import subprocess
from datetime import datetime
from pathlib import Path

import ollama
import pytest

from govrag.config import EMBEDDING_DIM, EMBEDDING_MODEL
from govrag.retrieval.index import build_corpus_index
from govrag.retrieval.metrics import load_cases, matches, run_case, summarize
from govrag.retrieval.report import RunInfo, write_run

REPO_ROOT = Path(__file__).resolve().parents[2]
MANIFEST = REPO_ROOT / "data" / "documents.json"
RAW_DIR = REPO_ROOT / "data" / "raw"
EVAL_FILE = REPO_ROOT / "evals" / "questions.jsonl"
EVALS_DIR = REPO_ROOT / "evals"
TEST_NAME = "tests/test_retrieval_eval.py::test_run_evaluation_and_save_report"
TOP_K = 5


@pytest.fixture(scope="module")
def corpus_index(tmp_path_factory):
    try:
        ollama.embed(model=EMBEDDING_MODEL, input="ping")
    except ConnectionError:
        pytest.skip("Ollama is not running; start it to run the retrieval evaluation.")
    if not (RAW_DIR / "company" / "ai-faq.html").exists():
        pytest.skip("Company documents are not present in data/raw/company/.")
    return build_corpus_index(MANIFEST, RAW_DIR, tmp_path_factory.mktemp("eval-index"))


def _git_commit() -> str:
    try:
        completed = subprocess.run(
            ["git", "rev-parse", "--short", "HEAD"],
            cwd=REPO_ROOT,
            capture_output=True,
            text=True,
            check=True,
        )
        return completed.stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return "unknown"


def test_question_set_has_30_cases_with_unique_ids():
    cases = load_cases(EVAL_FILE)

    assert len(cases) == 30
    assert len({case.case_id for case in cases}) == 30
    assert sum(case.expected is None for case in cases) == 4


def test_every_expected_text_exists_in_a_current_chunk(corpus_index):
    cases = load_cases(EVAL_FILE)
    missing = [
        case.case_id
        for case in cases
        if case.expected is not None
        and not any(
            matches(case.expected, case.docs, chunk.doc_id, chunk.text)
            and chunk.status == "current"
            for chunk in corpus_index.chunks
        )
    ]

    assert not missing, (
        f"Expected text not found in any current chunk for: {missing}. "
        "Fix the expected text in evals/questions.jsonl or the chunking."
    )


def test_run_evaluation_and_save_report(corpus_index):
    cases = load_cases(EVAL_FILE)
    results = [run_case(corpus_index, case) for case in cases]
    summary = summarize(results, top_k=TOP_K)
    now = datetime.now().astimezone()
    info = RunInfo(
        test_name=TEST_NAME,
        run_date=now.strftime("%Y-%m-%d"),
        run_time=now.strftime("%H:%M:%S"),
        commit=_git_commit(),
        embedding_model=EMBEDDING_MODEL,
        embedding_dim=EMBEDDING_DIM,
        indexed_chunks=len(corpus_index.chunks),
    )

    run_dir = write_run(results, summary, EVALS_DIR, info, top_k=TOP_K)

    assert len(list(run_dir.glob("Q*.md"))) == 30
    assert (run_dir / "index.html").exists()
    assert (run_dir / "results.json").exists()
    assert (EVALS_DIR / "index.html").exists()
    print(
        f"\nReport saved to {run_dir / 'index.html'}\n"
        f"Answerable: {summary.answerable}  Unanswerable: {summary.unanswerable}  "
        f"Hit rate @{TOP_K}: {summary.hit_rate:.1%}  MRR: {summary.mean_reciprocal_rank:.3f}"
    )
