<div align="center">

# GovRAG

**A governed RAG assistant that answers questions about AI regulation and company AI policy, with citations, evals, and guardrails.**

![status](https://img.shields.io/badge/status-in%20progress-orange)
![python](https://img.shields.io/badge/python-3.12+-blue)
![cost](https://img.shields.io/badge/cost-%240-brightgreen)
![license](https://img.shields.io/badge/license-MIT-lightgrey)

</div>

---

## Why this project

Enterprises want LLM apps they can **trust and audit**, not just demos. GovRAG shows the full path: retrieval, tool servers, evaluation, and governance, all built on a **zero-dollar budget** (local models, open source, free tiers).

## What it does

- 🔎 **RAG over real documents**: AI regulation texts plus the policies of a fictional company
- 📌 **Answers with citations**: every claim points to its source passage
- 🧩 **3 MCP servers**: Knowledge (retrieval), Policy (guardrails), and Audit (logging), deployable on AWS Lambda
- ✅ **Evals**: repeatable tests for answer quality and groundedness
- 🚧 **Governance layer**: input/output checks, audit logs, refusal when evidence is missing

> [!NOTE]
> **Meridian Logistics is a fictional company.** Its policies, tools, vendors and contacts in [`data/raw/company/`](data/raw/company/) were written for this project. The regulation texts (EU AI Act, GDPR, NIST AI RMF, OWASP) are real. GovRAG is a portfolio project, not legal advice.

## Architecture

![GovRAG architecture overview](docs/diagrams/architecture.png)

Full write-up: [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md). 

### Request flow

An answered question, from the user to a cited answer:

![Sequence diagram: answered question](docs/diagrams/sequence-1.png)

When the input is unsafe, evidence is missing, or the answer has no citation, GovRAG refuses and still logs the decision:

![Sequence diagram: refusal paths](docs/diagrams/sequence-2.png)


## Stack

| Area | Tools |
|---|---|
| Language | Python |
| Local LLM | Ollama (`qwen3.5:4b`, `embeddinggemma-2`) |
| Protocol | MCP (Model Context Protocol), official Python SDK |
| Cloud | AWS Free Plan (Lambda, API Gateway), added late |
| Web UI | HTML, CSS, JavaScript on GitHub Pages |
| Quality | Eval suite, tests |

## Quick start

```bash
git clone https://github.com/barucroj/govrag.git
cd govrag
uv sync
ollama pull qwen3.5:4b
ollama pull embeddinggemma-2
```

The fictional company documents are in the repository. The regulation texts are not: download these four into `data/raw/regulation/` with exactly these names (links checked on 2026-12-27):

| Save as | Source |
|---|---|
| `eu-ai-act-2024-1689.pdf` | [EU AI Act](https://op.europa.eu/o/opportal-service/download-handler?identifier=dc8116a1-3fe6-11ef-865a-01aa75ed71a1&format=pdf&language=en&productionSystem=cellar&part=) |
| `eu-gdpr-2016-679.pdf` | [GDPR](https://op.europa.eu/o/opportal-service/download-handler?identifier=3e485e15-11bd-11e6-ba9a-01aa75ed71a1&format=pdf&language=en&productionSystem=cellar&part=) |
| `nist-ai-100-1-ai-rmf.pdf` | [NIST AI RMF 1.0](https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.100-1.pdf) |
| `owasp-top10-llm-2025.pdf` | [OWASP Top 10 for LLM Applications 2025](https://owasp.org/www-project-top-10-for-large-language-model-applications/assets/PDF/OWASP-Top-10-for-LLMs-v2025.pdf) |

Then build the index and ask:

```bash
uv run python -m govrag.retrieval.index
uv run govrag "How long are AI chat logs kept?"
```

The answer comes with its source document, page and clause, or GovRAG says that it cannot answer. To explore the search step by step, open `evals/retrieval_explorer.ipynb`.

Tests: `uv run pytest`. Full answer evaluation with the local model (about three minutes): `uv run pytest -m slow`.

## Evaluation

Baseline from 2026-12-27, end of Phase 1. Full corpus (1,973 chunks), `embeddinggemma-2` and `qwen3.5:4b`, run locally.

| Question group | Expected passage in top 3 | In top 5 | Answers citing the right source |
|---|---|---|---|
| Company policy | 25 / 26 | 25 / 26 | 24 / 26 |
| Regulation | 11 / 11 | 11 / 11 | 11 / 11 |
| Privacy | 5 / 6 | 6 / 6 | 6 / 6 |
| **Total** | **41 / 43** | **42 / 43** | **41 / 43** |

GovRAG also refused all 10 questions that the corpus cannot answer.

**Known failures.** "¿Quién aprueba una excepción a la política de IA?" gets a wrong answer that cites the EU AI Act, although the English version works. "Must incidents be reported within 48 hours?" is refused, although the policy says 24 hours.

**Limits.** The question set is small and was written by the project. "Right source" checks the cited passage, not every statement in the answer. Results can change slightly between runs.

**On every push**, GitHub Actions runs the tests and a retrieval evaluation on the tracked documents, with saved embeddings and no model. That smaller corpus is easier, so it catches regressions but does not replace the table above, which is measured by hand.

## Roadmap

- [x] Phase 0: Foundations (repo, environment, policy corpus)
- [x] Phase 1: Baseline RAG with citations (CLI)
- [ ] Phase 2: Evals before features
- [ ] Phase 3: MCP microservices
- [ ] Phase 4: Agent and model gateway
- [ ] Phase 5: Deploy on AWS Free Plan (CORS and throttling)
- [ ] Phase 6: Governance layer
- [ ] Phase 7: Observability, web UI, and launch

## Principles

1. **$0 budget**: free tiers, local models, open source only
2. **Grounded answers**: no source, no claim
3. **Measured, not guessed**: every change is checked by evals

## Author

Built by **barucroj**.

## License

MIT
