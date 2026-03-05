from __future__ import annotations

from uuid import uuid4

from src.agent.confidence import estimate_grounding_confidence
from src.agent.planner import AgentPlanner
from src.agent.policy_router import PolicyRouter
from src.core.config import Settings
from src.domain.enums import EventType
from src.domain.errors import UnauthorizedToolError, ValidationError
from src.domain.schemas import (
    AgentRunRequest,
    AgentRunResponse,
    AuditEvent,
    AuthContext,
    RunStep,
    SearchRequest,
)
from src.governance.audit import AuditLogService
from src.governance.injection_defense import detect_prompt_injection
from src.governance.rbac import RBACPolicy
from src.observability.run_store import RunStore
from src.retrieval.ingest import RetrievalService
from src.tools.registry import ToolRegistry


class AgentRuntime:
    def __init__(
        self,
        settings: Settings,
        retrieval: RetrievalService,
        planner: AgentPlanner,
        tool_registry: ToolRegistry,
        rbac: RBACPolicy,
        policy_router: PolicyRouter,
        audit: AuditLogService,
        run_store: RunStore,
    ) -> None:
        self._settings = settings
        self._retrieval = retrieval
        self._planner = planner
        self._tool_registry = tool_registry
        self._rbac = rbac
        self._policy_router = policy_router
        self._audit = audit
        self._run_store = run_store

    def run(self, request: AgentRunRequest, auth: AuthContext) -> AgentRunResponse:
        run_id = str(uuid4())
        steps: list[RunStep] = []

        def add_step(name: str, detail: dict[str, object]) -> None:
            steps.append(RunStep(step=name, detail=detail))

        self._audit.log(
            AuditEvent(
                event_type=EventType.RUN_STARTED,
                run_id=run_id,
                actor_id=auth.user_id,
                actor_role=auth.role,
                resource="agent_runtime",
                action="start",
                result="ok",
                metadata={"query": request.query},
            )
        )
        add_step("run_started", {"query": request.query})

        injection_detected, pattern = detect_prompt_injection(request.query)
        if injection_detected:
            response = AgentRunResponse(
                run_id=run_id,
                status="blocked",
                answer="Request blocked due to unsafe instruction pattern.",
                steps=[
                    *steps,
                    RunStep(step="injection_blocked", detail={"pattern": pattern or "unknown"}),
                ],
            )
            self._audit.log(
                AuditEvent(
                    event_type=EventType.INJECTION_BLOCKED,
                    run_id=run_id,
                    actor_id=auth.user_id,
                    actor_role=auth.role,
                    resource="agent_runtime",
                    action="check_injection",
                    result="blocked",
                    metadata={"pattern": pattern or "unknown"},
                )
            )
            self._persist_run(run_id, request, response, steps)
            return response

        retrieval = self._retrieval.search(SearchRequest(query=request.query, top_k=5, filters={}))
        add_step("retrieval_completed", {"hits": len(retrieval.results)})
        self._audit.log(
            AuditEvent(
                event_type=EventType.RETRIEVAL_COMPLETED,
                run_id=run_id,
                actor_id=auth.user_id,
                actor_role=auth.role,
                resource="retrieval",
                action="search",
                result="ok",
                metadata={"hits": len(retrieval.results)},
            )
        )

        confidence = estimate_grounding_confidence(retrieval.results)
        proposal = self._planner.propose(request.query, customer_id=request.customer_id)
        add_step(
            "proposal",
            {
                "action_type": proposal.action_type.value,
                "tool_name": proposal.tool_call.tool_name if proposal.tool_call else None,
                "confidence": proposal.confidence,
            },
        )

        if proposal.tool_call is not None:
            tool_args = dict(proposal.tool_call.arguments)
            if proposal.tool_call.tool_name == "case_note_tool" and "author_id" in tool_args:
                tool_args["author_id"] = auth.user_id

            routing = self._policy_router.evaluate(
                auth=auth,
                run_id=run_id,
                action_type=proposal.action_type,
                tool_name=proposal.tool_call.tool_name,
                payload=tool_args,
            )
            add_step(
                "risk_evaluated",
                {"risk_level": routing.risk.level.value, "reasons": routing.risk.reasons},
            )

            if not routing.can_execute:
                response = AgentRunResponse(
                    run_id=run_id,
                    status="approval_required",
                    answer="High-risk action requires supervisor approval.",
                    citations=retrieval.results[:3],
                    approval_id=routing.approval_id,
                    risk_level=routing.risk.level,
                    steps=steps,
                )
                self._complete_run(run_id, auth, request, response, steps)
                return response

            try:
                tool_result = self._tool_registry.execute(
                    tool_name=proposal.tool_call.tool_name,
                    arguments=tool_args,
                    auth=auth,
                    rbac=self._rbac,
                    audit=self._audit,
                    run_id=run_id,
                )
            except (UnauthorizedToolError, ValidationError) as exc:
                tool_result = None
                add_step(
                    "tool_blocked",
                    {"tool_name": proposal.tool_call.tool_name, "error": str(exc)},
                )
                response = AgentRunResponse(
                    run_id=run_id,
                    status="blocked",
                    answer=f"Tool execution blocked: {exc}",
                    citations=retrieval.results[:3],
                    risk_level=routing.risk.level,
                    steps=steps,
                )
                self._complete_run(run_id, auth, request, response, steps)
                return response
            add_step(
                "tool_executed",
                {
                    "tool_name": proposal.tool_call.tool_name,
                    "ok": tool_result.ok,
                    "latency_ms": tool_result.latency_ms,
                },
            )

            if tool_result.ok:
                response = AgentRunResponse(
                    run_id=run_id,
                    status="completed",
                    answer=proposal.message,
                    citations=retrieval.results[:3],
                    tool_result=tool_result,
                    risk_level=routing.risk.level,
                    steps=steps,
                )
            else:
                response = AgentRunResponse(
                    run_id=run_id,
                    status="blocked",
                    answer=f"Tool execution failed: {tool_result.error}",
                    citations=retrieval.results[:3],
                    tool_result=tool_result,
                    risk_level=routing.risk.level,
                    steps=steps,
                )
            self._complete_run(run_id, auth, request, response, steps)
            return response

        if confidence < self._settings.abstain_confidence_threshold:
            response = AgentRunResponse(
                run_id=run_id,
                status="abstained",
                answer=(
                    "Insufficient grounded evidence to answer confidently. "
                    "Please provide more context or a specific policy reference."
                ),
                citations=retrieval.results[:3],
                steps=steps,
            )
            self._complete_run(run_id, auth, request, response, steps)
            return response

        answer = self._synthesize_answer(request.query, retrieval.results)
        response = AgentRunResponse(
            run_id=run_id,
            status="completed",
            answer=answer,
            citations=retrieval.results[:3],
            steps=steps,
        )
        self._complete_run(run_id, auth, request, response, steps)
        return response

    def _synthesize_answer(self, query: str, citations: list) -> str:
        if not citations:
            return "No relevant policy context found for this query."
        snippets = " ".join(hit.text[:180] for hit in citations[:2])
        return f"Policy-grounded response for '{query}': {snippets}"

    def _complete_run(
        self,
        run_id: str,
        auth: AuthContext,
        request: AgentRunRequest,
        response: AgentRunResponse,
        steps: list[RunStep],
    ) -> None:
        self._audit.log(
            AuditEvent(
                event_type=EventType.RUN_COMPLETED,
                run_id=run_id,
                actor_id=auth.user_id,
                actor_role=auth.role,
                resource="agent_runtime",
                action="complete",
                result=response.status,
                metadata={"status": response.status},
            )
        )
        self._persist_run(run_id, request, response, steps)

    def _persist_run(
        self,
        run_id: str,
        request: AgentRunRequest,
        response: AgentRunResponse,
        steps: list[RunStep],
    ) -> None:
        self._run_store.save(
            run_id=run_id,
            request=request.model_dump(),
            response=response.model_dump(mode="json"),
            trace=[step.model_dump(mode="json") for step in steps],
        )
