"""Retrieval metrics: did the expected passage come back, and at what rank."""

import json
from dataclasses import dataclass
from pathlib import Path

from govrag.retrieval.index import Embedder, SearchHit, VectorIndex, search


@dataclass(frozen=True)
class EvalCase:
    case_id: str
    question: str
    expected: (
        str | None
    )  # text that must appear in the correct chunk; None = no answer in corpus
    category: str = ""


@dataclass(frozen=True)
class CaseResult:
    case: EvalCase
    rank: int | None  # 1-based rank among current chunks, None if not found
    hits: list[SearchHit]  # all current chunks, best first

    @property
    def reciprocal_rank(self) -> float:
        return 1 / self.rank if self.rank else 0.0


@dataclass(frozen=True)
class Summary:
    answerable: int  # cases with an expected passage
    unanswerable: int  # cases with expected None; not scored, reported for inspection
    hit_rate: float  # share of answerable questions with the expected text in the top k
    mean_reciprocal_rank: float  # over answerable questions
    top_k: int


def load_cases(path: Path) -> list[EvalCase]:
    """Read one JSON object per line. 'question' is required; 'expected' may be null."""
    cases = []
    for number, line in enumerate(
        path.read_text(encoding="utf-8").splitlines(), start=1
    ):
        if not line.strip():
            continue
        item = json.loads(line)
        if "question" not in item or "expected" not in item:
            missing = [key for key in ("question", "expected") if key not in item]
            raise ValueError(
                f"{path} line {number} is missing keys: {', '.join(missing)}."
            )
        cases.append(
            EvalCase(
                case_id=item.get("id", f"line-{number}"),
                question=item["question"],
                expected=item["expected"],
                category=item.get("category", ""),
            )
        )
    if not cases:
        raise ValueError(f"{path} has no evaluation questions.")
    return cases


def run_case(
    index: VectorIndex, case: EvalCase, embedder: Embedder | None = None
) -> CaseResult:
    """Rank all current chunks for the question, so the rank of the expected passage is always known."""
    kwargs = {} if embedder is None else {"embedder": embedder}
    hits = search(
        index, case.question, top_k=len(index.chunks), status="current", **kwargs
    )
    rank = None
    if case.expected is not None:
        rank = next(
            (
                position
                for position, hit in enumerate(hits, start=1)
                if case.expected in hit.chunk.text
            ),
            None,
        )
    return CaseResult(case=case, rank=rank, hits=hits)


def summarize(results: list[CaseResult], top_k: int) -> Summary:
    if top_k <= 0:
        raise ValueError(f"top_k must be greater than 0, got {top_k}.")
    if not results:
        raise ValueError("Cannot summarize zero results.")
    answerable = [result for result in results if result.case.expected is not None]
    if not answerable:
        raise ValueError("No answerable cases to score: every case has expected=null.")

    hits_at_k = sum(
        1 for result in answerable if result.rank is not None and result.rank <= top_k
    )
    return Summary(
        answerable=len(answerable),
        unanswerable=len(results) - len(answerable),
        hit_rate=hits_at_k / len(answerable),
        mean_reciprocal_rank=sum(r.reciprocal_rank for r in answerable)
        / len(answerable),
        top_k=top_k,
    )
