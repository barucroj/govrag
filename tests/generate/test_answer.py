"""Tests for answers, citations and refusals. The model is faked, so Ollama is not needed."""

import json
from dataclasses import replace

import pytest

from govrag.cli import render
from govrag.generate.answer import answer_question, format_citation
from govrag.generate.numbers import unsupported_numbers
from govrag.retrieval.index import SearchHit
from tests.retrieval.fakes import make_chunk

CHUNKS = [
    replace(make_chunk("policy-0000", "Logs are kept for 365 days."), page=2),
    make_chunk("policy-0001", "Report within 24 hours."),
]


def _ask(reply, chunks=CHUNKS):
    raw = reply if isinstance(reply, str) else json.dumps(reply)
    return answer_question(
        index=None,
        question="How long are logs kept?",
        searcher=lambda _index, _question, top_k: [SearchHit(1.0, c) for c in chunks],
        generator=lambda _system, _prompt: raw,
    )


def test_answer_carries_the_cited_passages_once():
    answer = _ask({"answerable": True, "answer": "365 days.", "citations": [1, 1]})

    assert answer.text == "365 days."
    assert answer.citations == [CHUNKS[0]]


@pytest.mark.parametrize(
    "reply",
    [
        {"answerable": False, "answer": "", "citations": []},
        {"answerable": True, "answer": "365 days.", "citations": []},
        {"answerable": True, "answer": "365 days.", "citations": [3]},
        {"answerable": True, "answer": " ", "citations": [1]},
        "not json",
    ],
)
def test_refuses_without_an_answer_backed_by_a_valid_citation(reply):
    answer = _ask(reply)

    assert answer.text is None
    assert answer.refusal_reason
    assert "can't answer" in render(answer)


def test_refuses_when_nothing_is_retrieved():
    assert _ask("unused", chunks=[]).text is None


def test_citation_shows_page_and_clause():
    chunk = replace(CHUNKS[0], kind="clause", number="7.1")

    assert format_citation(chunk).endswith("page 2, clause 7.1")


def test_refuses_when_a_figure_is_not_in_the_cited_passage():
    answer = _ask({"answerable": True, "answer": "90 days.", "citations": [1]})

    assert answer.text is None


@pytest.mark.parametrize(
    ("answer", "source", "unsupported"),
    [
        ("EUR 35,000,000 or 7%", "EUR 35 000 000 or up to 7 %", set()),
        ("within 2 days", "not later than two days", set()),
        ("up to 1,5 million or 3 %", "EUR 1 500 000", {"3"}),
        ("35 millones de euros", "EUR 35 000 000", set()),
        ("35 millones de euros", "EUR 1 500 000", {"35000000"}),
    ],
)
def test_unsupported_numbers(answer, source, unsupported):
    assert unsupported_numbers(answer, source) == unsupported
