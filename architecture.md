# Governed Finance Ops Copilot Architecture

## 1) Problem Statement and Regulatory Constraints

The system supports retail banking operations teams that need rapid access to policy and process knowledge while remaining compliant with AML/KYC and privacy obligations.

Key constraints:
- Sensitive customer data must be protected and redacted in operational logs.
- High-risk actions must not execute autonomously.
- Tool use must be permissioned and auditable.
- Model behavior must be observable and testable over time (regression safe).

## 2) System Context and Trust Boundaries

Trust boundaries:
- User/API boundary: authenticated user context enters system.
- Agent/tool boundary: LLM-generated intents are validated before any tool execution.
- Data boundary: customer/profile data and policy corpus are access-controlled.
- Governance boundary: risk and approval policy is deterministic code/config, not prompt-only.

## 3) Component Architecture and Data Flow

Single run flow:
1. API receives user query + role context.
2. Runtime creates `run_id` and trace context.
3. Prompt injection defense checks user input.
4. Retrieval performs hybrid search over policy corpus.
5. Planner proposes either direct answer, tool invocation, or clarification.
6. Governance evaluates RBAC + risk classification.
7. Low-risk permitted actions execute via tool registry.
8. High-risk actions create approval request and halt execution.
9. Response returned with citations, decision status, and trace identifiers.
10. Audit events persisted for each critical step.

## 4) Governance Model

### Role Matrix
- `service_agent`: retrieval, read tools, low-risk case notes.
- `senior_agent`: all service agent capabilities + broader query limits.
- `compliance_analyst`: compliance/policy tools and audit views.
- `supervisor`: approval authority for high-risk actions.
- `platform_admin`: full control for operational maintenance.

### Tool Permissions
- Explicit per-role allowlist.
- Deny-by-default for unknown tools.
- Argument schema validation before execution.

### Risk Taxonomy
- `low`: read-only, non-sensitive, operationally reversible.
- `medium`: potentially sensitive but non-monetary changes.
- `high`: monetary impact, sensitive customer updates, potential compliance impact.

### Approval Protocol
- High-risk actions create immutable approval request with action payload hash.
- Decision must be performed by authorized approver role.
- Final action state linked to approval decision in audit trail.

### Audit Event Schema
- `event_id`, `event_type`, `timestamp`, `run_id`, `actor_role`, `resource`, `action`, `result`, `metadata`.

## 5) Retrieval Design

### Chunking Strategy
- Section-aware chunking with overlap.
- Preserve `section_title`, `doc_type`, `effective_date`, and compliance tags.

### Metadata Schema
- Document-level: `source`, `owner`, `jurisdiction`, `policy_family`, `effective_date`.
- Chunk-level: `chunk_id`, `position`, `section`, inherited document tags.

### Hybrid Ranking
- Vector similarity over dense embeddings.
- Keyword search via FTS/BM25-style scoring.
- Reciprocal rank fusion combines both lists.

### Grounding Strategy
- Response includes top supporting chunks and source identifiers.
- Runtime abstains when evidence confidence is below threshold.

## 6) Tooling Design

### Tool Contract
- Name, purpose, argument schema, required permissions, risk hints.
- Standard result envelope: `ok`, `data`, `error`, `latency_ms`.

### Validation and Failure Handling
- Pydantic schema validation for args.
- Permission checks pre-execution.
- Controlled exceptions mapped to structured failure taxonomy.

### Safe Execution Patterns
- Read-only SQL tool enforces `SELECT` only.
- Simulation tool for high-risk operations (no external side effects).
- Case-note tool scoped to internal notes only.

## 7) Evaluation Framework

Dataset categories:
- straightforward policy QA
- ambiguous requests
- missing-context abstain cases
- adversarial injection attempts
- high-risk escalation cases
- low-risk auto-execution cases

Metrics:
- Retrieval: recall@k, MRR
- Generation: groundedness, citation coverage
- Tooling: tool selection accuracy, argument correctness
- Governance: escalation/refusal compliance rate
- Ops: latency and cost statistics

CI policy:
- Fail build on metric regression beyond thresholds in `configs/evals.yaml`.

## 8) Observability and Replay

- OpenTelemetry spans for API, retrieval, planning, tool execution, governance decisions.
- Structured logs with `run_id`, `trace_id`, `user_role`, and failure codes.
- Replay model stores inputs, planner choices, tool args, outputs, and policy decisions.
- Bad runs can be replayed for root-cause analysis.

## 9) Deployment Topology and Local/Prod Parity

Local:
- FastAPI app container
- Postgres + pgvector container

Production path:
- Containerized services behind API gateway.
- Managed Postgres-compatible store.
- External tracing backend and secrets manager.

## 10) Tradeoffs, Risks, and Upgrade Path

Tradeoffs:
- Postgres-first retrieval simplifies operations; can evolve to dedicated search infra.
- Deterministic governance increases engineering effort but improves auditability.

Risks:
- Retrieval misses key clauses.
- Over/under-escalation.
- Prompt injection attempts.

Planned upgrades:
- SSO integration.
- richer admin UI.
- policy-as-code DSL and signed approval workflows.
