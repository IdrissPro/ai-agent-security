# Governed Finance Ops Copilot

Production-grade, eval-first AI agent platform for regulated retail banking operations with AML/KYC and privacy governance.

## What This Repository Demonstrates
- FastAPI backend with modular services for retrieval, agent runtime, governance, evals, and observability.
- Hybrid retrieval over internal policy documents (vector + keyword + reciprocal-rank fusion).
- Governed tool use with RBAC, risk classification, approval gates, audit events, and prompt-injection defenses.
- Evaluation harness for retrieval, tool behavior, policy compliance, and regression safety.
- Structured logs, traces, replayable run artifacts, and lightweight admin/demo UI.

## Architecture Snapshot
- `src/app`: API routes and dependency wiring.
- `src/retrieval`: ingestion/chunking/search/fusion abstractions.
- `src/agent`: planning/execution with confidence and governance routing.
- `src/governance`: RBAC, risk rules, approvals, audit, PII redaction, injection defense.
- `src/tools`: typed tool contracts and finance-domain tools.
- `src/evals`: dataset, metrics, runner, reports.
- `src/observability`: run traces, failure taxonomy, replay utilities.

Read full architecture in [architecture.md](architecture.md).

## Quick Start
1. Create environment and install:
```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -e ".[dev]"
```

2. Copy environment template:
```bash
cp .env.example .env
```

3. Start local services:
```bash
docker compose up -d postgres
```

4. Run API:
```bash
make run-api
```

5. Run tests:
```bash
make test
```

## Main API Endpoints
- `GET /healthz`
- `POST /v1/ingest/documents`
- `POST /v1/retrieval/search`
- `POST /v1/agent/runs`
- `GET /v1/agent/runs/{run_id}`
- `POST /v1/approvals/{approval_id}/decision`
- `GET /v1/audit/events`
- `POST /v1/evals/run`
- `GET /v1/evals/runs/{eval_run_id}`

## Safety Boundaries in This Version
- Autonomous actions are limited to read-only operations and low-risk internal case notes.
- High-risk actions are blocked or escalated to approval.
- PII values are redacted in audit logs.
- Tool execution is permissioned and schema validated.

## Local Demo Flow
1. Ingest sample policy docs.
2. Query policy/operations questions.
3. Trigger low-risk action (case note) and observe direct execution.
4. Trigger high-risk action and observe approval creation.
5. Approve/deny through approvals endpoint and inspect audit trail.
6. Run eval suite and inspect metrics output.
