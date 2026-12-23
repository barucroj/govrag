"""Save an evaluation run to evals/<YYYY-MM-DD>/ and rebuild the evals index page.

Each run folder contains:
    index.html      the page to open in a browser
    results.json    the same data, machine-readable
    Q01.md ...      one Markdown file per question with the retrieved passages
"""

import json
import shutil
from dataclasses import asdict, dataclass
from pathlib import Path

from govrag.retrieval.html_report import render_evals_index, render_run_page
from govrag.retrieval.metrics import CaseResult, Summary, matches, summarize

REPORTED_KS = (3, 5, 10)


@dataclass(frozen=True)
class RunInfo:
    test_name: (
        str  # the test that produced the run, e.g. tests/test_retrieval_eval.py::...
    )
    run_date: str  # YYYY-MM-DD, also the folder name
    run_time: str  # HH:MM:SS, local time
    commit: str  # short git commit hash, or "unknown"
    embedding_model: str
    embedding_dim: int
    indexed_chunks: int


def write_run(
    results: list[CaseResult],
    summary: Summary,
    evals_dir: Path,
    info: RunInfo,
    top_k: int,
) -> Path:
    """Write the run into evals/<run_date>/, replacing any earlier run from the same day."""
    run_dir = evals_dir / info.run_date
    if run_dir.exists():
        shutil.rmtree(run_dir)
    run_dir.mkdir(parents=True)

    for result in results:
        (run_dir / f"{result.case.case_id}.md").write_text(
            _question_markdown(result, top_k), encoding="utf-8"
        )
    data = _as_json(results, summary, info, top_k)
    (run_dir / "results.json").write_text(
        json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    (run_dir / "index.html").write_text(render_run_page(data), encoding="utf-8")
    write_evals_index(evals_dir)
    return run_dir


def write_evals_index(evals_dir: Path) -> Path:
    """Rebuild evals/index.html, listing every run folder that has a results.json."""
    runs = []
    for results_file in sorted(evals_dir.glob("*/results.json"), reverse=True):
        runs.append(json.loads(results_file.read_text(encoding="utf-8")))
    page = evals_dir / "index.html"
    page.write_text(render_evals_index(runs), encoding="utf-8")
    return page


def verdict(result: CaseResult, top_k: int) -> str:
    if result.case.expected is None:
        return "NO ANSWER EXPECTED"
    if result.rank is None:
        return "MISS (not among current chunks)"
    if result.rank <= top_k:
        return f"HIT (rank {result.rank})"
    return f"MISS (rank {result.rank}, outside top {top_k})"


def _flat(text: str) -> str:
    return " ".join(text.split())


def _question_markdown(result: CaseResult, top_k: int) -> str:
    case = result.case
    expected = (
        repr(case.expected)
        if case.expected is not None
        else "none (question should not be answered from the corpus)"
    )
    lines = [
        f"# {case.case_id}: {case.question}",
        "",
        f"- Category: {case.category or 'n/a'}",
        f"- Expected text: {expected}",
        f"- Verdict @{top_k}: {verdict(result, top_k)}",
        f"- Rank: {result.rank if result.rank is not None else 'n/a'}",
        f"- Reciprocal rank: {result.reciprocal_rank:.3f}",
        "",
        f"## Top {top_k} current results",
        "",
        "| # | score | status | document | page | contains expected | text |",
        "|---|---|---|---|---|---|---|",
    ]
    for position, hit in enumerate(result.hits[:top_k], start=1):
        chunk = hit.chunk
        page = chunk.page if chunk.page is not None else "-"
        is_match = case.expected is not None and matches(
            case.expected, case.docs, chunk.doc_id, chunk.text
        )
        contains = "yes" if is_match else ""
        text = _flat(chunk.text).replace("|", "\\|")
        lines.append(
            f"| {position} | {hit.score:.3f} | {chunk.status} | {chunk.doc_id} | "
            f"{page} | {contains} | {text} |"
        )
    lines.append("")
    return "\n".join(lines)


def _as_json(
    results: list[CaseResult], summary: Summary, info: RunInfo, top_k: int
) -> dict:
    return {
        "run": asdict(info),
        "top_k": top_k,
        "summary": {
            "answerable": summary.answerable,
            "unanswerable": summary.unanswerable,
            "hit_rate": summary.hit_rate,
            "mean_reciprocal_rank": summary.mean_reciprocal_rank,
            "hit_rate_at": {
                str(k): summarize(results, top_k=k).hit_rate for k in REPORTED_KS
            },
        },
        "cases": [
            {
                "id": result.case.case_id,
                "category": result.case.category,
                "question": result.case.question,
                "expected": result.case.expected,
                "docs": list(result.case.docs),
                "rank": result.rank,
                "reciprocal_rank": result.reciprocal_rank,
                "verdict": verdict(result, top_k),
                "top_results": [
                    {
                        "rank": position,
                        "score": hit.score,
                        "chunk_id": hit.chunk.chunk_id,
                        "doc_id": hit.chunk.doc_id,
                        "status": hit.chunk.status,
                        "page": hit.chunk.page,
                        "text": hit.chunk.text,
                    }
                    for position, hit in enumerate(result.hits[:top_k], start=1)
                ],
            }
            for result in results
        ],
    }
