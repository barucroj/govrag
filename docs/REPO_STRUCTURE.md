# Repository structure

This is the target layout. A folder is created only when the phase that uses it starts, so some of these do not exist yet. Today the repo has `data/raw/`, `src/govrag/`, `tests/` and `evals/`.

```
GovRAG/
├── README.md
├── AGENTS.md
├── pyproject.toml
├── uv.lock
├── .python-version
├── .gitignore
├── .gitattributes             # keeps PDF and Word files byte for byte
├── .github/workflows/ci.yml    # lint, tests and retrieval evaluation on each push
├── docs/
│   ├── ARCHITECTURE.md
│   ├── REPO_STRUCTURE.md
│   └── diagrams/
├── data/
│   ├── SOURCES.md              # where every document came from
│   ├── raw/                    # originals, never edited
│   │   ├── company/            # fictional company documents (tracked in git)
│   │   ├── reference/          # background reading written for the project (tracked)
│   │   └── regulation/         # public texts you download (not tracked)
│   ├── processed/              # clean text with metadata (generated, not tracked)
│   └── index/                  # vectors (generated, not tracked)
├── evals/
│   ├── *questions.jsonl        # the evaluation questions, one file per group (tracked)
│   ├── ci_embeddings.npz       # saved vectors for the CI evaluation (tracked)
│   ├── retrieval_explorer.ipynb # search step by step, with your own questions
│   ├── phase1_walkthrough.ipynb # the whole Phase 1 path, from a file to a cited answer
│   ├── index.html              # list of daily runs (generated, not tracked)
│   ├── 2026-12-19/             # daily run (generated, not tracked)
│   └── 2026-12-19-fase1/       # evaluation run (generated, not tracked)
├── src/govrag/
│   ├── ingest/                 # extract, clean, chunk
│   ├── retrieval/              # embed, search
│   ├── generate/               # prompt and answer with citations
│   └── cli.py
├── tests/                      # mirrors src/govrag/
│   ├── test_config.py          # config.py
│   ├── ingest/                 # tests for src/govrag/ingest/
│   └── retrieval/              # tests for src/govrag/retrieval/ (fakes.py holds shared fakes)
└── temp/                       # scratch space (not tracked)
```

## Rules

1. `data/raw/` is read-only. Cleaning code writes to `data/processed/`.
2. Everything under `processed/` and `index/` must be reproducible with one command.
3. Each document has an id, a version, a status (current or superseded) and a source in `data/SOURCES.md`.
4. Evals never live under `data/`, so the assistant cannot index its own answers.

## Pipeline

`raw` (PDF, DOCX, HTML, CSV, Markdown) → extract text → clean → chunk with metadata → embed → `index`

## Evaluation runs

Each run of `tests/retrieval/test_retrieval_eval.py` writes `evals/<YYYY-MM-DD>/` (HTML page, `results.json` and one Markdown file per question) and rebuilds `evals/index.html`. Running again on the same day replaces that day's folder.

Evaluation runs are not published. Every folder under `evals/` is ignored by `.gitignore`. Runs stay on the local machine, and the README shows the summary.

## Evaluation in CI

GitHub Actions has neither Ollama nor the regulation texts, so `tests/retrieval/test_ci_eval.py` evaluates retrieval on the tracked documents with the vectors saved in `evals/ci_embeddings.npz`. It never skips. When a tracked document, the chunking or a question changes, the pre-commit hook rebuilds the file (Ollama must be running) and stops the commit, so you can add the new file and commit again. To rebuild it by hand:

```bash
uv run python -m govrag.retrieval.saved_embeddings
```

## Ignored by git

`.gitignore` excludes:

- Secrets and local environments: `.env`, `.venv/`.
- Local models and generated data: `data/raw/regulation/`, `data/processed/`, `data/index/`.
- Daily evaluation runs (`evals/<date>/`) and `evals/index.html`. Runs named `<date>-faseN` are kept.
- Local planning notes: `docs/STATUS.md`, `data/SOURCES.md`.
- Scratch space and drawing backups: `temp/`, `*.drawio`.

To rebuild the regulation folder on a new machine, download each file from the URLs in `data/SOURCES.md`.
