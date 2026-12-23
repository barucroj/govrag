"""Answer every evaluation question with the real model and save the answers.

Slow (about two minutes), so it only runs when asked: uv run pytest -m slow
Writes evals/<YYYY-MM-DD>-answers/answers.md, which is not tracked in git.
"""

from datetime import datetime
from pathlib import Path

import ollama
import pytest

from govrag.config import GENERATION_MODEL
from govrag.generate.answer import answer_question, format_citation
from govrag.retrieval.metrics import load_cases, matches

EVALS_DIR = Path(__file__).resolve().parents[2] / "evals"
QUESTION_FILES = ("questions", "regulation_questions", "privacy_questions")
MIN_RIGHT_SOURCE = 0.85


@pytest.mark.slow
def test_answers_cite_the_right_source_and_unknowns_are_refused(corpus_index):
    try:
        ollama.show(GENERATION_MODEL)
    except (ConnectionError, ollama.ResponseError):
        pytest.skip(f"{GENERATION_MODEL} is not available in Ollama.")

    cases = [
        case
        for name in (*QUESTION_FILES, "unanswerable_questions")
        for case in load_cases(EVALS_DIR / f"{name}.jsonl")
    ]
    right_source, wrongly_answered = 0, []
    report = ["# Answers", ""]
    for case in cases:
        answer = answer_question(corpus_index, case.question)
        if case.expected is None:
            verdict = "refused, as expected" if answer.text is None else "SHOULD REFUSE"
            if answer.text is not None:
                wrongly_answered.append(case.case_id)
        elif answer.text is None:
            verdict = "REFUSED, but the corpus has the answer"
        elif any(
            matches(case.expected, case.docs, chunk.doc_id, chunk.text)
            for chunk in answer.citations
        ):
            verdict = "right source"
            right_source += 1
        else:
            verdict = "OTHER SOURCE, check the answer"
        report += [
            f"## {case.case_id}: {case.question}",
            "",
            f"- Verdict: {verdict}",
            f"- Expected text: {case.expected or 'none'}",
            f"- Answer: {answer.text or answer.refusal_reason}",
            *[f"- Source: {format_citation(chunk)}" for chunk in answer.citations],
            "",
        ]

    today = datetime.now().astimezone().strftime("%Y-%m-%d")
    run_dir = EVALS_DIR / f"{today}-answers"
    run_dir.mkdir(exist_ok=True)
    (run_dir / "answers.md").write_text("\n".join(report), encoding="utf-8")

    answerable = sum(case.expected is not None for case in cases)
    print(f"\nRight source: {right_source}/{answerable}. Report: {run_dir}")
    assert not wrongly_answered
    assert right_source / answerable >= MIN_RIGHT_SOURCE
