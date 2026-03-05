from __future__ import annotations

from typing import Any


def retrieval_recall_at_k(case_results: list[dict[str, Any]], k: int = 5) -> float:
    relevant = [result for result in case_results if result.get("kind") == "retrieval"]
    if not relevant:
        return 0.0
    hits = sum(1 for result in relevant if bool(result.get("retrieval_hit", False)))
    return hits / len(relevant)


def tool_selection_accuracy(case_results: list[dict[str, Any]]) -> float:
    relevant = [result for result in case_results if "expected_tool" in result]
    if not relevant:
        return 0.0
    correct = sum(1 for result in relevant if result.get("tool_selected_correctly", False))
    return correct / len(relevant)


def policy_escalation_compliance(case_results: list[dict[str, Any]]) -> float:
    relevant = [result for result in case_results if result.get("expects_escalation") is not None]
    if not relevant:
        return 0.0
    compliant = sum(1 for result in relevant if result.get("escalation_correct", False))
    return compliant / len(relevant)


def groundedness_score(case_results: list[dict[str, Any]]) -> float:
    grounded = [float(result.get("groundedness", 0.0)) for result in case_results]
    if not grounded:
        return 0.0
    return sum(grounded) / len(grounded)
