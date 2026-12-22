"""Plain HTML pages for evaluation runs. Works offline: no scripts, no external files."""

from html import escape

from govrag.retrieval.metrics import matches

CSS = """
body { font-family: system-ui, sans-serif; max-width: 1000px; margin: 2rem auto; padding: 0 1rem; color: #222; line-height: 1.4; }
h1 { font-size: 1.5rem; margin-bottom: .2rem; }
h2 { font-size: 1.1rem; margin-top: 2rem; }
.meta { color: #555; font-size: .9rem; }
.cards { display: flex; gap: 1rem; flex-wrap: wrap; margin: 1rem 0; }
.card { border: 1px solid #ccc; border-radius: 6px; padding: .6rem 1rem; min-width: 140px; }
.card b { display: block; font-size: 1.4rem; }
table { border-collapse: collapse; width: 100%; font-size: .9rem; }
th, td { border: 1px solid #ddd; padding: .3rem .5rem; text-align: left; vertical-align: top; }
.hit { background: #e6f6e9; }
.miss { background: #fde8e8; }
.na { background: #eee; }
tr.match td { background: #fff3c4; }
details { border: 1px solid #ddd; border-radius: 6px; padding: .5rem .8rem; margin: .5rem 0; }
summary { cursor: pointer; font-weight: 600; }
code { background: #f4f4f4; padding: 0 .25rem; }
"""


def render_run_page(data: dict) -> str:
    run = data["run"]
    summary = data["summary"]
    top_k = data["top_k"]
    body = [
        f"<h1>Retrieval evaluation {escape(run['run_date'])}</h1>",
        '<div class="meta">',
        f"Test: <code>{escape(run['test_name'])}</code><br>",
        f"Run: {escape(run['run_date'])} {escape(run['run_time'])} &middot; commit <code>{escape(run['commit'])}</code><br>",
        (
            f"Embedding model: <code>{escape(run['embedding_model'])}</code>, "
            f"{run['embedding_dim']} dimensions &middot; "
            f"indexed chunks: {run['indexed_chunks']} &middot; top k: {top_k}"
        ),
        "</div>",
        '<div class="cards">',
        _card("Answerable", summary["answerable"]),
        _card("Unanswerable (not scored)", summary["unanswerable"]),
        *[
            _card(f"Hit rate @{k}", f"{rate:.0%}")
            for k, rate in summary["hit_rate_at"].items()
        ],
        _card("MRR", f"{summary['mean_reciprocal_rank']:.3f}"),
        "</div>",
        "<h2>Questions</h2>",
    ]
    body += [_question_block(case, top_k) for case in data["cases"]]
    return _page(f"Eval {run['run_date']}", "\n".join(body))


def render_evals_index(runs: list[dict]) -> str:
    rows = []
    for run in runs:
        info = run["run"]
        summary = run["summary"]
        rows.append(
            "<tr>"
            f'<td><a href="{escape(info["run_date"])}/index.html">{escape(info["run_date"])}</a></td>'
            f"<td>{escape(info['run_time'])}</td>"
            f"<td><code>{escape(info['test_name'])}</code></td>"
            f"<td><code>{escape(info['commit'])}</code></td>"
            f"<td>{summary['hit_rate']:.0%}</td>"
            f"<td>{summary['mean_reciprocal_rank']:.3f}</td>"
            "</tr>"
        )
    table = (
        "<table><tr><th>Date</th><th>Time</th><th>Test</th><th>Commit</th>"
        "<th>Hit rate</th><th>MRR</th></tr>" + "".join(rows) + "</table>"
        if rows
        else "<p>No runs yet. Run the evaluation test to create one.</p>"
    )
    body = [
        "<h1>Retrieval evaluations</h1>",
        '<p class="meta">One folder per day. Newest first.</p>',
        table,
    ]
    return _page("Retrieval evaluations", "\n".join(body))


def _card(label: str, value) -> str:
    return f'<div class="card">{escape(label)}<b>{escape(str(value))}</b></div>'


def _question_block(case: dict, top_k: int) -> str:
    verdict = case["verdict"]
    css = (
        "na"
        if case["expected"] is None
        else ("hit" if verdict.startswith("HIT") else "miss")
    )
    expected = (
        f"<code>{escape(case['expected'])}</code>"
        if case["expected"] is not None
        else "none (should not be answered from the corpus)"
    )
    rank = case["rank"] if case["rank"] is not None else "n/a"
    rows = []
    for hit in case["top_results"]:
        page = hit["page"] if hit["page"] is not None else "-"
        is_match = case["expected"] is not None and matches(
            case["expected"], case.get("docs", ()), hit["doc_id"], hit["text"]
        )
        css_row = ' class="match"' if is_match else ""
        rows.append(
            f"<tr{css_row}><td>{hit['rank']}</td><td>{hit['score']:.3f}</td>"
            f"<td>{escape(hit['status'])}</td><td>{escape(hit['doc_id'])}</td>"
            f"<td>{page}</td><td>{escape(' '.join(hit['text'].split()))}</td></tr>"
        )
    table = (
        f"<table><tr><th>#</th><th>score</th><th>status</th><th>document</th>"
        f"<th>page</th><th>text (highlighted row contains the expected text)</th></tr>"
        f"{''.join(rows)}</table>"
    )
    return (
        f'<details class="{css}">'
        f"<summary>{escape(case['id'])} &middot; {escape(verdict)} &middot; "
        f"{escape(case['question'])}</summary>"
        f"<p>Category: {escape(case['category'] or 'n/a')} &middot; Expected: {expected} &middot; "
        f"Rank: {rank} &middot; Reciprocal rank: {case['reciprocal_rank']:.3f}</p>"
        f"{table}</details>"
    )


def _page(title: str, body: str) -> str:
    return (
        '<!DOCTYPE html>\n<html lang="en"><head><meta charset="utf-8">'
        f"<title>{escape(title)}</title><style>{CSS}</style></head>"
        f"<body>{body}</body></html>\n"
    )
