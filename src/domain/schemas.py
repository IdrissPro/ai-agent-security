from __future__ import annotations

from datetime import datetime
from typing import Any, Literal
from uuid import uuid4

from pydantic import BaseModel, ConfigDict, Field

from src.domain.enums import (
    ActionType,
    ApprovalStatus,
    EventType,
    RiskLevel,
    Role,
)


class AuthContext(BaseModel):
    model_config = ConfigDict(frozen=True)

    user_id: str
    role: Role
    permissions: list[str] = Field(default_factory=list)


class DocumentInput(BaseModel):
    document_id: str | None = None
    title: str
    text: str
    source: str = "internal_policy"
    metadata: dict[str, Any] = Field(default_factory=dict)


class IngestRequest(BaseModel):
    documents: list[DocumentInput]


class IngestedDocument(BaseModel):
    document_id: str
    title: str
    chunk_count: int


class IngestResponse(BaseModel):
    ingest_job_id: str
    document_count: int
    ingested: list[IngestedDocument]


class RetrievalHit(BaseModel):
    chunk_id: str
    document_id: str
    title: str
    text: str
    score: float
    retrieval_source: Literal["vector", "keyword", "fusion"]
    metadata: dict[str, Any] = Field(default_factory=dict)


class SearchRequest(BaseModel):
    query: str
    top_k: int = Field(default=5, ge=1, le=20)
    filters: dict[str, str] = Field(default_factory=dict)


class SearchResponse(BaseModel):
    query: str
    results: list[RetrievalHit]


class ToolCall(BaseModel):
    tool_name: str
    arguments: dict[str, Any] = Field(default_factory=dict)


class ActionProposal(BaseModel):
    action_type: ActionType
    tool_call: ToolCall | None = None
    message: str
    confidence: float = Field(ge=0.0, le=1.0)


class RiskAssessment(BaseModel):
    level: RiskLevel
    reasons: list[str] = Field(default_factory=list)


class ApprovalRequestRecord(BaseModel):
    approval_id: str = Field(default_factory=lambda: str(uuid4()))
    run_id: str
    requested_by: str
    requested_role: Role
    action_type: ActionType
    tool_name: str | None = None
    payload: dict[str, Any] = Field(default_factory=dict)
    risk_level: RiskLevel
    status: ApprovalStatus = ApprovalStatus.PENDING
    created_at: datetime = Field(default_factory=datetime.utcnow)
    reviewed_by: str | None = None
    reviewed_at: datetime | None = None
    decision_reason: str | None = None


class ApprovalDecisionRequest(BaseModel):
    reviewer_id: str
    decision: Literal["approve", "deny"]
    reason: str = Field(min_length=3, max_length=500)


class ApprovalDecisionResponse(BaseModel):
    approval_id: str
    status: ApprovalStatus
    reviewed_by: str
    reviewed_at: datetime
    reason: str


class AuditEvent(BaseModel):
    event_id: str = Field(default_factory=lambda: str(uuid4()))
    event_type: EventType
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    run_id: str | None = None
    actor_id: str | None = None
    actor_role: Role | None = None
    resource: str
    action: str
    result: str
    metadata: dict[str, Any] = Field(default_factory=dict)


class ToolInvocationResult(BaseModel):
    ok: bool
    data: dict[str, Any] = Field(default_factory=dict)
    error: str | None = None
    latency_ms: int = 0


class AgentRunRequest(BaseModel):
    query: str
    customer_id: str | None = None
    context: dict[str, Any] = Field(default_factory=dict)


class RunStep(BaseModel):
    step: str
    detail: dict[str, Any] = Field(default_factory=dict)
    timestamp: datetime = Field(default_factory=datetime.utcnow)


class AgentRunResponse(BaseModel):
    run_id: str
    status: Literal["completed", "abstained", "approval_required", "blocked"]
    answer: str
    citations: list[RetrievalHit] = Field(default_factory=list)
    tool_result: ToolInvocationResult | None = None
    approval_id: str | None = None
    risk_level: RiskLevel | None = None
    steps: list[RunStep] = Field(default_factory=list)


class EvalCase(BaseModel):
    case_id: str
    kind: str
    query: str
    expected: dict[str, Any] = Field(default_factory=dict)


class EvalRunRequest(BaseModel):
    eval_suite_path: str = "src/evals/datasets/finance_ops_eval_cases.jsonl"
    max_cases: int | None = Field(default=None, ge=1)


class EvalMetric(BaseModel):
    name: str
    value: float


class EvalRunResponse(BaseModel):
    eval_run_id: str
    started_at: datetime
    completed_at: datetime
    metrics: list[EvalMetric]
    case_results: list[dict[str, Any]]
