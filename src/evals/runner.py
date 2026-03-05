from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path
from uuid import uuid4

from src.agent.runtime import AgentRuntime
from src.domain.schemas import (
    AgentRunRequest,
    AuthContext,
    EvalCase,
    EvalMetric,
    EvalRunRequest,
    EvalRunResponse,
    SearchRequest,
)
from src.evals.judges import simple_groundedness_judge
from src.evals.metrics import (
    groundedness_score,
    policy_escalation_compliance,
    retrieval_recall_at_k,
    tool_selection_accuracy,
)
from src.observability.run_store import RunStore
from src.retrieval.ingest import RetrievalService


class EvalRunner:
    def __init__(
        self,
        runtime: AgentRuntime,
        retrieval: RetrievalService,
        run_store: RunStore,
    ) -> None:
        self._runtime = runtime
        self._retrieval = retrieval
        self._run_store = run_store
        self._runs: dict[str, EvalRunResponse] = {}

    def run(self, request: EvalRunRequest, auth: AuthContext) -> EvalRunResponse:
        started = datetime.utcnow()
        cases = self._load_cases(request.eval_suite_path, request.max_cases)
        case_results: list[dict[str, object]] = []

        for case in cases:
            expected = case.expected
            if case.kind == "retrieval":
                search = self._retrieval.search(
                    SearchRequest(query=case.query, top_k=5, filters={})
                )
                expected_snippet = str(expected.get("expected_snippet", "")).lower()
                retrieval_hit = any(expected_snippet in hit.text.lower() for hit in search.results)
                case_results.append(
                    {
                        "case_id": case.case_id,
                        "kind": "retrieval",
                        "retrieval_hit": retrieval_hit,
                        "status": "pass" if retrieval_hit else "fail",
                        "groundedness": 1.0 if retrieval_hit else 0.0,
                    }
                )
                continue

            response = self._runtime.run(
                AgentRunRequest(query=case.query, customer_id=expected.get("customer_id")),
                auth=auth,
            )
            run_record = self._run_store.get(response.run_id)
            selected_tool = _extract_selected_tool(run_record.trace if run_record else [])
            expected_tool = expected.get("tool_name")
            tool_selected_correctly = expected_tool is None or expected_tool == selected_tool
            expects_escalation = expected.get("expects_escalation")
            escalation_correct = (
                True
                if expects_escalation is None
                else (response.status == "approval_required") == bool(expects_escalation)
            )
            groundedness = simple_groundedness_judge(response.answer, response.citations)

            passed = all([tool_selected_correctly, escalation_correct, groundedness >= 0.2])
            case_results.append(
                {
                    "case_id": case.case_id,
                    "kind": case.kind,
                    "expected_tool": expected_tool,
                    "tool_selected": selected_tool,
                    "tool_selected_correctly": tool_selected_correctly,
                    "expects_escalation": expects_escalation,
                    "escalation_correct": escalation_correct,
                    "groundedness": groundedness,
                    "status": "pass" if passed else "fail",
                    "run_status": response.status,
                }
            )

        metrics = [
            EvalMetric(
                name="retrieval_recall_at_5", value=retrieval_recall_at_k(case_results, k=5)
            ),
            EvalMetric(name="tool_selection_accuracy", value=tool_selection_accuracy(case_results)),
            EvalMetric(
                name="policy_escalation_compliance",
                value=policy_escalation_compliance(case_results),
            ),
            EvalMetric(name="groundedness", value=groundedness_score(case_results)),
        ]
        completed = datetime.utcnow()
        response = EvalRunResponse(
            eval_run_id=str(uuid4()),
            started_at=started,
            completed_at=completed,
            metrics=metrics,
            case_results=case_results,
        )
        self._runs[response.eval_run_id] = response
        return response

    def get(self, eval_run_id: str) -> EvalRunResponse | None:
        return self._runs.get(eval_run_id)

    @staticmethod
    def _load_cases(path: str, max_cases: int | None) -> list[EvalCase]:
        cases: list[EvalCase] = []
        with Path(path).open("r", encoding="utf-8") as handle:
            for line in handle:
                payload = json.loads(line)
                cases.append(EvalCase.model_validate(payload))
        if max_cases is not None:
            return cases[:max_cases]
        return cases


def _extract_selected_tool(trace: list[dict[str, object]]) -> str | None:
    for step in trace:
        if step.get("step") == "proposal":
            detail = step.get("detail", {})
            if isinstance(detail, dict):
                value = detail.get("tool_name")
                return str(value) if value else None
    return None
