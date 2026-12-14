# GovRAG Architecture

GovRAG is a governed AI assistant. It answers questions about AI regulation and a fictional company AI usage policy, cites the exact passage behind every answer, refuses when it is not sure, and logs every decision.

Example question: "Can I paste customer emails into this AI tool?"

Source: [Zero-cost AI portfolio project proposal](https://claude.ai/artifact/6zvQb6mZsoYFXEgBzaeme6)

## High-level flow

```
 User
  │
  ▼
 UI (static HTML, CSS, JavaScript on GitHub Pages)
  │
  ▼
 Agent orchestrator  ── tool-calling loop ──────────────────────────┐
  │                                                                  │
  ├─► Policy server (MCP)      PII detection, prompt-injection checks │
  │                                                                  │
  ├─► Knowledge server (MCP)   retrieve passages with citations      │
  │        └─ vector store (LanceDB on S3, or pgvector locally)      │
  │                                                                  │
  ├─► Model gateway           Groq / Gemini / Ollama, with fallback  │
  │                                                                  │
  ├─► Output check (Policy)   answer must cite a passage, or refuse  │
  │                                                                  │
  └─► Audit server (MCP)  ◄──── writes every step of the trace ◄─────┘
           └─ DynamoDB, append-only
```

The question goes from the UI to the orchestrator. The orchestrator checks it with the Policy server, retrieves passages from the Knowledge server, asks the model through the gateway, checks the answer again, and writes the full trace to the Audit server.

Each MCP server is its own Lambda function, with its own folder, tests, and deploy. That separation is what makes this a microservice architecture rather than a single app.

## Components

| Component | Responsibility | Phase |
|---|---|---|
| Knowledge server (MCP) | Chunk, embed, index, and search the corpus. Returns passages with page-level citations. | 1 (local), 3 (MCP), 5 (Lambda) |
| Policy server (MCP) | Input checks (PII, prompt injection) and output checks (citation required, PII blocked). | 3, 6 |
| Audit server (MCP) | Append-only log of requests, tool calls, model, prompt version, and decisions. | 3, 5 |
| Agent orchestrator | Tool-calling loop over the three servers, with retries, timeouts, and cost and latency budgets per request. | 4 |
| Model gateway | Routes to Groq, Gemini, or Ollama, and falls back on errors or rate limits. | 4 |
| UI | Static HTML, CSS, and JavaScript chat page on GitHub Pages. States that it is an AI system, shows sources and refusals. Calls the API Gateway endpoint. | 7 (CLI in Phase 1) |
| Eval suite | 50 to 100 questions with expected sources. Measures retrieval hit rate, faithfulness, and refusal rate. Runs in CI. | 2 |
| Red-team suite | 30+ adversarial prompts (injection, jailbreak, data exfiltration) run in CI. | 6 |

Each MCP server is built on the official MCP Python SDK with Streamable HTTP. The servers are stateless, which fits Lambda.

## Data

- Public: EU AI Act, NIST AI RMF, OWASP Top 10 for LLM and Agentic applications, and similar regulatory texts.
- Synthetic: a fictional company AI usage policy (2 to 3 pages) written for this project.
- Corpus size: under about 2,000 pages, so the index fits in free storage.
- No personal or confidential data.

## Zero-cost stack

| Layer | Choice | Free limit or catch |
|---|---|---|
| Local LLM | Ollama with a small open-weight model | Free, CPU or GPU. 16 GB RAM is comfortable. 8 GB works with 3B to 4B models. |
| Demo LLM | Groq, Google AI Studio, or OpenRouter free models | No card. Limits change often. |
| Embeddings | fastembed or sentence-transformers (local, ONNX) | Free. Index built offline. Only the query is embedded at runtime. |
| Vector store | LanceDB on S3, or pgvector in Docker locally | Free. No always-on database. |
| MCP servers | Official MCP Python SDK | Free, open source |
| Compute and API | AWS Lambda and API Gateway HTTP API | Lambda always free: 1M requests and 400,000 GB-seconds a month |
| Audit log | DynamoDB | Always free: 25 GB |
| Logs and alarms | CloudWatch | Always free: 10 metrics, 10 alarms, 5 GB of logs |
| Infrastructure as code | AWS SAM or Terraform | Free |
| CI/CD | GitHub Actions on a public repo | Free for public repos |
| Evals | promptfoo, Ragas, or DeepEval | Open source. Free LLM tier or local model as judge. |
| Guardrails | Microsoft Presidio (PII) plus custom injection rules | Open source |
| Tracing | OpenTelemetry and Langfuse (self-hosted in Docker) | Free locally |
| UI hosting | GitHub Pages (static HTML, CSS, JavaScript) | Free. Streamlit is an optional quick prototype only. |

Do not use: NAT gateways, load balancers, EC2 or EBS left running, Elastic IPs, OpenSearch, or Bedrock as the demo model.

## Governance controls

| Control | What is built | Maps to |
|---|---|---|
| Input guardrails | PII redaction; prompt-injection checks on user input and retrieved text | OWASP LLM01, LLM02; NIST AI RMF Manage |
| Output guardrails | Answer must cite a retrieved passage or refuse; block PII | NIST AI RMF Measure |
| Least-privilege tools | Each MCP server has its own IAM role | OWASP Agentic: excessive agency |
| Audit trail | Append-only DynamoDB log | ISO/IEC 42001 records; EU AI Act Art. 12 |
| Transparency | UI states it is AI and shows sources | EU AI Act Art. 50 |
| Model and system card | One page per model: purpose, limits, eval scores, failure modes | NIST AI RMF Map; ISO/IEC 42001 |
| Risk register | 10 to 15 risks with likelihood, impact, control, owner | ISO/IEC 42001; NIST AI RMF Govern |
| Red-team suite | 30+ adversarial prompts in CI | OWASP Top 10; NIST AI RMF Measure |
| Supply-chain hygiene | Pinned dependencies with hashes, Dependabot, SBOM in CI | Lesson from the March 2026 LiteLLM incident |

Documents live in `governance/`, readable by an auditor.

## Public demo safeguards

The demo is public and has no login, so protect the free quota:

- **CORS:** configure CORS on API Gateway so the browser on GitHub Pages can call the API. Allow only the GitHub Pages origin.
- **Throttling:** enable API Gateway throttling (rate and burst limits) and a usage cap so nobody can exhaust the free tier.
- Keep the zero-spend budget alert on, and keep the guardrails (Policy server) in front of every request.

## Deployment

- Phases 0 to 4 run on the laptop with no AWS account.
- Phase 5 opens the AWS account on the Free Plan (6-month window). Set up MFA on root, an IAM user for daily work, and a zero-spend budget alert first.
- Phases 5 to 7 fit inside that window.

## Phases

| Phase | Weeks | Focus | Ships |
|---|---|---|---|
| 0 | 1 | Foundations: repo, uv, Docker, Ollama, pre-commit; write the policy; collect documents | Repo with README, this diagram, and `docs/` corpus |
| 1 | 2 to 3 | Baseline RAG: chunk, embed, index locally, answer with citations | CLI with page-level citations and a write-up on chunking |
| 2 | 4 | Evals before features | Eval report in the README with a baseline score; CI runs evals on each push |
| 3 | 5 to 7 | MCP microservices: Knowledge, Policy, Audit servers, each with its own tests and Dockerfile; run with Docker Compose | Three MCP servers usable from Claude Desktop, with a demo video |
| 4 | 8 to 9 | Agent orchestrator and model gateway with fallback | Eval comparison across 2 or 3 models: quality, latency, cost per answer |
| 5 | 10 to 12 | Deploy on AWS Free Plan: Lambda, S3, DynamoDB, SAM or Terraform. Configure CORS and API Gateway throttling | Live API URL and a deploy-on-merge pipeline |
| 6 | 13 to 14 | Governance layer: guardrails, audit trail, risk register, model card, red-team | `governance/` folder; red-team results in the eval report |
| 7 | 15 to 16 | Observability and launch: tracing, cost-per-answer dashboard, CloudWatch alarms, HTML/CSS/JS web UI on GitHub Pages, polished README | Public web demo, case study post, 3-minute walkthrough, portfolio page |

Time commitment: 8 to 10 hours a week. If behind, cut scope inside a phase. Never skip Phase 2 or Phase 6.

## Open decisions

- Final Ollama model. Current pick: `qwen3.5:4b` for generation, `embeddinggemma-2` for embeddings. Confirm both in Phase 1.
- Vector store for the cloud demo: LanceDB on S3 or another free option.
- UI: decided. CLI in Phase 1, optional Streamlit prototype if useful, final HTML/CSS/JS UI on GitHub Pages in Phase 7.
- Exact MCP tool names and input schemas. Define them in Phase 3.
