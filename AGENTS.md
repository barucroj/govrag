Guidance for AI coding agents contributing to this repository.

Project overview
GovRAG is a governed retrieval-augmented generation (RAG) assistant. It combines document retrieval, three Model Context Protocol (MCP) servers, an evaluation suite, and a governance layer. The project is a professional portfolio piece, so code quality, documentation, and reproducibility take priority over scale.

Budget constraint
The project operates on a zero-dollar budget. Every change must respect this constraint.

Prefer local models served through Ollama and open-source libraries.
Do not introduce paid APIs, paid SaaS services, or dependencies that incur usage charges.
Do not add API keys for billed services.
Cloud infrastructure is limited to the AWS Free Plan and is introduced no earlier than Phase 5.
Do not create cloud resources that may generate charges, such as NAT gateways, always-on compute beyond free limits, or provisioned services.
Before adding a dependency or service, verify that it is free. If uncertain, raise the question before proceeding.
Do not execute commands that provision billable resources without explicit approval.
The public demo has no login. Any API exposed on AWS must have API Gateway throttling and CORS restricted to the web UI origin before it is made public.
Hardware constraints
The development machine has 16 GB of RAM and a 6 GB GPU. Use models of approximately 4 billion parameters or fewer. Avoid models of 7 billion parameters or more unless the target hardware is documented as changing.

Engineering standards
Keep implementations simple and readable. Avoid speculative abstractions.
Make small, focused commits with descriptive messages.
Add or update tests and evaluations whenever behavior changes.
Keep the README accurate, and update the roadmap when a phase is completed.
Never commit secrets, .env files, or credentials.
Commands
uv sync          # Install dependencies
uv run pytest    # Run the test suite
