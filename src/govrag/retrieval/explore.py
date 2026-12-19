"""Interactive console for searching the local index and checking retrieval quality.

Run with: uv run python -m govrag.retrieval.explore

Type a question to see the top results. Commands:
    :k N     show N results (default 5)
    :all     toggle including superseded chunks (default: current only)
    :eval    run evals/questions.jsonl and print hit rate, MRR and misses
    :help    show this list
    :q       quit
"""

from pathlib import Path

from govrag.retrieval.index import SearchHit, VectorIndex, load_index, search
from govrag.retrieval.metrics import CaseResult, load_cases, run_case, summarize

ROOT = Path(__file__).resolve().parents[3]
INDEX_DIR = ROOT / "data" / "index"
EVAL_FILE = ROOT / "evals" / "questions.jsonl"
SNIPPET_LENGTH = 110

HELP = (
    "Commands: :k N (results), :all (toggle superseded), :eval (run metrics), "
    ":help, :q (quit). Anything else is a question."
)


def format_hit(position: int, hit: SearchHit) -> str:
    chunk = hit.chunk
    page = f"p.{chunk.page}" if chunk.page is not None else "-"
    snippet = " ".join(chunk.text.split())[:SNIPPET_LENGTH]
    return (
        f"{position:>2}  {hit.score:6.3f}  {chunk.status:<10}  {chunk.doc_id:<28} "
        f"{page:<6} {snippet}"
    )


def format_eval(results: list[CaseResult], index: VectorIndex, top_k: int) -> str:
    lines = []
    for number, result in enumerate(results, start=1):
        if result.case.expected is None:
            verdict = "NO ANSWER EXPECTED (not scored)"
        elif result.rank is not None and result.rank <= top_k:
            verdict = f"HIT  rank {result.rank}"
        elif result.rank is not None:
            verdict = f"MISS rank {result.rank} (outside top {top_k})"
        else:
            verdict = "MISS not among current chunks"
        lines.append(f"{number}. {verdict}  | {result.case.question}")
        lines.append(f"     expected: {result.case.expected!r}")
        if result.case.expected is None:
            continue
        if result.rank is None:
            in_superseded = any(
                result.case.expected in chunk.text and chunk.status == "superseded"
                for chunk in index.chunks
            )
            where = (
                "it exists only in superseded chunks, so the filter is correct to hide it"
                if in_superseded
                else "no chunk contains it: check the chunking or the expected text"
            )
            lines.append(f"     why: {where}")
        elif result.rank > top_k and result.hits:
            best = result.hits[0].chunk
            lines.append(
                f"     top result was {best.doc_id} p.{best.page}: {' '.join(best.text.split())[:SNIPPET_LENGTH]!r}"
            )
    return "\n".join(lines)


def run_eval(index: VectorIndex, top_k: int) -> str:
    cases = load_cases(EVAL_FILE)
    results = [run_case(index, case) for case in cases]
    summary = summarize(results, top_k=top_k)
    header = (
        f"Answerable: {summary.answerable}   Unanswerable: {summary.unanswerable}   "
        f"Hit rate @{summary.top_k}: {summary.hit_rate:.0%}   "
        f"MRR: {summary.mean_reciprocal_rank:.3f}"
    )
    return header + "\n" + format_eval(results, index, top_k)


def main() -> None:
    index = load_index(INDEX_DIR)
    top_k = 5
    include_superseded = False
    print(f"Loaded {len(index.chunks)} chunks. {HELP}")

    while True:
        try:
            line = input("\nquery> ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            break
        if not line:
            continue
        if line in (":q", ":quit", ":exit"):
            break
        if line == ":help":
            print(HELP)
        elif line.startswith(":k"):
            try:
                top_k = int(line.split()[1])
                if top_k <= 0:
                    raise ValueError
                print(f"Showing top {top_k} results.")
            except (IndexError, ValueError):
                print("Usage: :k N, where N is a number greater than 0.")
        elif line == ":all":
            include_superseded = not include_superseded
            scope = "all statuses" if include_superseded else "current only"
            print(f"Searching {scope}.")
        elif line == ":eval":
            print(run_eval(index, top_k))
        elif line.startswith(":"):
            print(f"Unknown command '{line}'. {HELP}")
        else:
            hits = search(
                index,
                line,
                top_k=top_k,
                status=None if include_superseded else "current",
            )
            if not hits:
                print("No results.")
                continue
            print(
                f"{'#':>2}  {'score':>6}  {'status':<10}  {'document':<28} {'page':<6} text"
            )
            for position, hit in enumerate(hits, start=1):
                print(format_hit(position, hit))


if __name__ == "__main__":
    main()
