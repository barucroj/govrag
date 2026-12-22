"""Run the retrieval evaluation questions against the real corpus and save the results.

Each run writes evals/<YYYY-MM-DD>/ (index.html, results.json, one Markdown file per
question) and rebuilds evals/index.html. Running again on the same day replaces that
day's folder. Requires Ollama and the company documents; the test skips when either is missing.
"""

import subprocess
from datetime import datetime
from pathlib import Path

import pytest

from govrag.config import EMBEDDING_DIM, EMBEDDING_MODEL
from govrag.retrieval.metrics import load_cases, matches, run_case, summarize
from govrag.retrieval.report import RunInfo, write_run

REPO_ROOT = Path(__file__).resolve().parents[2]
EVAL_FILE = REPO_ROOT / "evals" / "questions.jsonl"
EVALS_DIR = REPO_ROOT / "evals"
TEST_NAME = "tests/test_retrieval_eval.py::test_run_evaluation_and_save_report"
TOP_K = 5

# Lowest acceptable hit rate at TOP_K for each question file.
MIN_HIT_RATE = {
    "questions": 0.9,
    "regulation_questions": 0.9,
    "privacy_questions": 0.8,
}


def _all_cases():
    return [c for name in MIN_HIT_RATE for c in load_cases(EVALS_DIR / f"{name}.jsonl")]


@pytest.mark.parametrize(("name", "minimum"), MIN_HIT_RATE.items())
def test_hit_rate_does_not_regress(corpus_index, name, minimum):
    cases = load_cases(EVALS_DIR / f"{name}.jsonl")
    results = [run_case(corpus_index, case) for case in cases]
    rates = {k: summarize(results, top_k=k).hit_rate for k in (3, 5, 10)}
    print(f"\n{name}: " + "  ".join(f"@{k} {rate:.1%}" for k, rate in rates.items()))

    assert rates[TOP_K] >= minimum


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
    cases = _all_cases()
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
        "Fix the expected text in the question files or the chunking."
    )


def test_run_evaluation_and_save_report(corpus_index):
    cases = _all_cases()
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

    assert len(list(run_dir.glob("[QRP]*.md"))) == len(cases)
    assert (run_dir / "index.html").exists()
    assert (run_dir / "results.json").exists()
    assert (EVALS_DIR / "index.html").exists()
    print(
        f"\nReport saved to {run_dir / 'index.html'}\n"
        f"Answerable: {summary.answerable}  Unanswerable: {summary.unanswerable}  "
        f"Hit rate @{TOP_K}: {summary.hit_rate:.1%}  MRR: {summary.mean_reciprocal_rank:.3f}"
    )
