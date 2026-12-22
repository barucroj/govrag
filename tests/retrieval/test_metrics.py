"""Unit tests for retrieval metrics. They use a fake embedder, so Ollama is not needed."""

import json

import pytest

from govrag.retrieval.metrics import (
    CaseResult,
    EvalCase,
    load_cases,
    matches,
    run_case,
    summarize,
)
from tests.retrieval.fakes import axis_embedder as _axis_embedder
from tests.retrieval.fakes import built_index as _built_index


def test_load_cases_reads_jsonl(tmp_path):
    path = tmp_path / "questions.jsonl"
    path.write_text(
        json.dumps({"question": "How long?", "expected": "365 days"}) + "\n\n",
        encoding="utf-8",
    )

    cases = load_cases(path)

    assert cases == [
        EvalCase(
            case_id="line-1", question="How long?", expected="365 days", category=""
        )
    ]


def test_load_cases_names_missing_keys(tmp_path):
    path = tmp_path / "questions.jsonl"
    path.write_text(json.dumps({"question": "How long?"}), encoding="utf-8")

    with pytest.raises(ValueError, match="line 1 is missing keys: expected"):
        load_cases(path)


def test_run_case_finds_rank_of_expected_text(tmp_path):
    index = _built_index(tmp_path)
    case = EvalCase(
        case_id="t1", question="logs kept for 365 days", expected="365 days"
    )

    result = run_case(index, case, embedder=_axis_embedder)

    assert result.rank == 1


def test_run_case_ignores_superseded_chunks(tmp_path):
    index = _built_index(tmp_path)
    case = EvalCase(
        case_id="t2", question="logs kept for 180 days", expected="180 days"
    )

    result = run_case(index, case, embedder=_axis_embedder)

    assert result.rank is None


def test_summarize_computes_hit_rate_and_mrr():
    case = EvalCase(case_id="t", question="q", expected="x")
    results = [
        CaseResult(case=case, rank=1, hits=[]),
        CaseResult(case=case, rank=2, hits=[]),
        CaseResult(case=case, rank=None, hits=[]),
    ]

    summary = summarize(results, top_k=2)

    assert summary.hit_rate == pytest.approx(2 / 3)
    assert summary.mean_reciprocal_rank == pytest.approx((1 + 0.5 + 0) / 3)


def test_summarize_excludes_unanswerable_cases_from_scoring():
    answerable = EvalCase(case_id="a", question="q", expected="x")
    unanswerable = EvalCase(case_id="u", question="q", expected=None)
    results = [
        CaseResult(case=answerable, rank=1, hits=[]),
        CaseResult(case=unanswerable, rank=None, hits=[]),
    ]

    summary = summarize(results, top_k=5)

    assert summary.answerable == 1
    assert summary.unanswerable == 1
    assert summary.hit_rate == 1.0
    assert summary.mean_reciprocal_rank == 1.0


def test_run_case_does_not_rank_unanswerable_questions(tmp_path):
    index = _built_index(tmp_path)
    case = EvalCase(case_id="u", question="logs", expected=None)

    result = run_case(index, case, embedder=_axis_embedder)

    assert result.rank is None
    assert result.hits  # still returns the ranked results for inspection


def test_summarize_rejects_empty_input():
    with pytest.raises(ValueError, match="Cannot summarize zero results"):
        summarize([], top_k=5)


def test_matches_ignores_line_breaks():
    assert matches("before it is published", (), "policy", "before it\nis published")


def test_matches_rejects_other_documents():
    assert matches("365 days", ("ai-usage-policy",), "ai-usage-policy-pdf", "365 days")
    assert not matches("365 days", ("ai-usage-policy",), "eu-ai-act", "365 days")
