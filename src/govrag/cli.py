"""Ask GovRAG a question from the command line."""

import argparse
import sys
from pathlib import Path

import ollama

from govrag.generate.answer import (
    DEFAULT_TOP_K,
    Answer,
    answer_question,
    format_citation,
)
from govrag.retrieval.index import load_index

INDEX_DIR = Path(__file__).resolve().parents[2] / "data" / "index"


def render(answer: Answer) -> str:
    if answer.text is None:
        return (
            f"I can't answer that from the indexed documents ({answer.refusal_reason})."
        )
    sources = "\n".join(
        f"[{number}] {format_citation(chunk)}"
        for number, chunk in enumerate(answer.citations, start=1)
    )
    return f"{answer.text}\n\nSources:\n{sources}"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="govrag", description=__doc__)
    parser.add_argument("question", help="the question, in quotes")
    parser.add_argument(
        "--top-k", type=int, default=DEFAULT_TOP_K, help="passages given to the model"
    )
    args = parser.parse_args(argv)
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    try:
        answer = answer_question(load_index(INDEX_DIR), args.question, args.top_k)
    except (OSError, ValueError, ollama.ResponseError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1
    print(render(answer))
    return 0


if __name__ == "__main__":
    sys.exit(main())
