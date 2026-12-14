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

- 🔎 **RAG over real documents**: AI regulation texts plus a fictional company AI policy
- 📌 **Answers with citations**: every claim points to its source passage
- 🧩 **3 MCP servers**: Knowledge (retrieval), Policy (guardrails), and Audit (logging), deployable on AWS Lambda
- ✅ **Evals**: repeatable tests for answer quality and groundedness
- 🚧 **Governance layer**: input/output checks, audit logs, refusal when evidence is missing

## Architecture

![GovRAG architecture overview](docs/diagrams/architecture.png)

Full write-up: [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md). Editable source: [architecture.drawio](docs/diagrams/architecture.drawio).

### Request flow

An answered question, from the user to a cited answer:

![Sequence diagram: answered question](docs/diagrams/sequence-1.png)

When the input is unsafe, evidence is missing, or the answer has no citation, GovRAG refuses and still logs the decision:

![Sequence diagram: refusal paths](docs/diagrams/sequence-2.png)

Editable source: [sequence.drawio](docs/diagrams/sequence.drawio).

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

> Full run instructions will land as each phase ships.

## Roadmap

- [x] Phase 0: Foundations (repo, environment, policy corpus)
- [ ] Phase 1: Baseline RAG with citations (CLI)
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

Built by **baruc** as a portfolio project toward remote AI engineering roles.

## License

MIT
