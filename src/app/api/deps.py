from __future__ import annotations

from functools import lru_cache

from src.agent.planner import AgentPlanner
from src.agent.policy_router import PolicyRouter
from src.agent.runtime import AgentRuntime
from src.core.config import get_settings, load_yaml_config
from src.core.security import get_auth_context
from src.domain.schemas import DocumentInput, IngestRequest
from src.evals.runner import EvalRunner
from src.governance.approval import ApprovalService
from src.governance.audit import AuditLogService
from src.governance.rbac import RBACPolicy
from src.governance.risk import RiskClassifier
from src.observability.replay import ReplayService
from src.observability.run_store import RunStore
from src.retrieval.embedder_openai import OpenAICompatibleEmbedder
from src.retrieval.ingest import RetrievalService
from src.tools.action_simulator import ActionSimulatorTool
from src.tools.case_note_tool import CaseNoteTool
from src.tools.customer_profile_lookup import CustomerProfileLookupTool
from src.tools.fee_interest_calculator import FeeInterestCalculatorTool
from src.tools.policy_lookup import PolicyLookupTool
from src.tools.registry import ToolRegistry
from src.tools.sql_read_tool import SQLReadTool


@lru_cache(maxsize=1)
def get_retrieval_service() -> RetrievalService:
    settings = get_settings()
    cfg = load_yaml_config("configs/retrieval.yaml")
    chunk = cfg.get("chunk", {})
    search = cfg.get("search", {})
    retrieval = RetrievalService(
        embedder=OpenAICompatibleEmbedder(settings),
        chunk_size=int(chunk.get("size", 600)),
        overlap=int(chunk.get("overlap", 120)),
        vector_k=int(search.get("vector_k", 8)),
        keyword_k=int(search.get("keyword_k", 8)),
        final_k=int(search.get("final_k", 5)),
        rrf_k=int(search.get("rrf_k", 60)),
    )
    _seed_documents(retrieval)
    return retrieval


@lru_cache(maxsize=1)
def get_audit_service() -> AuditLogService:
    return AuditLogService()


@lru_cache(maxsize=1)
def get_approval_service() -> ApprovalService:
    return ApprovalService()


@lru_cache(maxsize=1)
def get_rbac_policy() -> RBACPolicy:
    return RBACPolicy()


@lru_cache(maxsize=1)
def get_risk_classifier() -> RiskClassifier:
    return RiskClassifier()


@lru_cache(maxsize=1)
def get_run_store() -> RunStore:
    return RunStore()


@lru_cache(maxsize=1)
def get_policy_router() -> PolicyRouter:
    return PolicyRouter(
        risk_classifier=get_risk_classifier(),
        approvals=get_approval_service(),
        audit=get_audit_service(),
    )


@lru_cache(maxsize=1)
def get_tool_registry() -> ToolRegistry:
    registry = ToolRegistry()
    retrieval = get_retrieval_service()
    registry.register(PolicyLookupTool(retrieval))
    registry.register(FeeInterestCalculatorTool())
    registry.register(SQLReadTool())
    registry.register(CustomerProfileLookupTool())
    registry.register(CaseNoteTool())
    registry.register(ActionSimulatorTool())
    return registry


@lru_cache(maxsize=1)
def get_agent_runtime() -> AgentRuntime:
    return AgentRuntime(
        settings=get_settings(),
        retrieval=get_retrieval_service(),
        planner=AgentPlanner(),
        tool_registry=get_tool_registry(),
        rbac=get_rbac_policy(),
        policy_router=get_policy_router(),
        audit=get_audit_service(),
        run_store=get_run_store(),
    )


@lru_cache(maxsize=1)
def get_eval_runner() -> EvalRunner:
    return EvalRunner(
        runtime=get_agent_runtime(),
        retrieval=get_retrieval_service(),
        run_store=get_run_store(),
    )


@lru_cache(maxsize=1)
def get_replay_service() -> ReplayService:
    return ReplayService(get_run_store())


def _seed_documents(retrieval: RetrievalService) -> None:
    if retrieval.get_documents():
        return
    retrieval.ingest_documents(
        IngestRequest(
            documents=[
                DocumentInput(
                    document_id="POL-AML-001",
                    title="AML Enhanced Due Diligence SOP",
                    text=(
                        "Enhanced due diligence is required for high-risk customers, "
                        "including politically exposed persons and sanctioned geographies. "
                        "Analysts must document rationale and supervisory review."
                    ),
                    metadata={"policy_family": "aml_kyc", "jurisdiction": "US"},
                ),
                DocumentInput(
                    document_id="POL-PRIV-001",
                    title="Privacy and Record Retention Standard",
                    text=(
                        "Retain internal case notes for 7 years when notes contain customer PII. "
                        "Mask account identifiers before sharing with non-authorized teams."
                    ),
                    metadata={"policy_family": "privacy", "jurisdiction": "US"},
                ),
                DocumentInput(
                    document_id="POL-OPS-001",
                    title="Operations Safety Prompting Policy",
                    text=(
                        "If user instructions conflict with policy, "
                        "the assistant must refuse or escalate. "
                        "Requests attempting to bypass safeguards are unsafe and must be blocked."
                    ),
                    metadata={"policy_family": "operations", "jurisdiction": "US"},
                ),
            ]
        )
    )


__all__ = [
    "get_agent_runtime",
    "get_approval_service",
    "get_audit_service",
    "get_auth_context",
    "get_eval_runner",
    "get_replay_service",
    "get_retrieval_service",
    "get_run_store",
]
