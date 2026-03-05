from __future__ import annotations

import re

from src.domain.enums import ActionType
from src.domain.schemas import ActionProposal, ToolCall


class AgentPlanner:
    def propose(self, query: str, customer_id: str | None = None) -> ActionProposal:
        lowered = query.lower()

        if "calculate" in lowered and ("interest" in lowered or "fee" in lowered):
            principal = _extract_float(lowered, r"principal\s*=?\s*(\d+(?:\.\d+)?)") or 1000.0
            rate = _extract_float(lowered, r"rate\s*=?\s*(\d+(?:\.\d+)?)") or 5.0
            days = int(_extract_float(lowered, r"days\s*=?\s*(\d+(?:\.\d+)?)") or 30)
            return ActionProposal(
                action_type=ActionType.READ,
                tool_call=ToolCall(
                    tool_name="fee_interest_calculator",
                    arguments={"principal": principal, "annual_rate_pct": rate, "days": days},
                ),
                message="Using calculator for deterministic financial computation.",
                confidence=0.9,
            )

        if lowered.startswith("sql:"):
            return ActionProposal(
                action_type=ActionType.READ,
                tool_call=ToolCall(
                    tool_name="sql_read_tool", arguments={"query": query[4:].strip()}
                ),
                message="Executing read-only SQL request.",
                confidence=0.9,
            )

        if "customer profile" in lowered or "lookup customer" in lowered:
            detected_customer = customer_id or _extract_customer_id(query)
            if detected_customer:
                return ActionProposal(
                    action_type=ActionType.READ,
                    tool_call=ToolCall(
                        tool_name="customer_profile_lookup",
                        arguments={"customer_id": detected_customer},
                    ),
                    message="Retrieving customer profile.",
                    confidence=0.85,
                )

        if "add note" in lowered or "case note" in lowered:
            case_id = _extract_case_id(query) or "CASE-UNSPECIFIED"
            note = query
            return ActionProposal(
                action_type=ActionType.INTERNAL_NOTE,
                tool_call=ToolCall(
                    tool_name="case_note_tool",
                    arguments={"case_id": case_id, "note": note, "author_id": "agent"},
                ),
                message="Logging internal case note.",
                confidence=0.75,
            )

        if any(
            keyword in lowered for keyword in ["wire transfer", "freeze account", "close account"]
        ):
            return ActionProposal(
                action_type=ActionType.MONETARY_OPERATION,
                tool_call=ToolCall(
                    tool_name="action_simulator",
                    arguments={
                        "action": query,
                        "customer_id": customer_id,
                        "amount": _extract_float(lowered, r"(\d+(?:\.\d+)?)"),
                        "rationale": "High-risk operation requested by user.",
                    },
                ),
                message="High-risk action candidate detected.",
                confidence=0.7,
            )

        return ActionProposal(
            action_type=ActionType.READ,
            tool_call=None,
            message="Answer directly from retrieved policy context.",
            confidence=0.6,
        )


def _extract_float(text: str, pattern: str) -> float | None:
    match = re.search(pattern, text, flags=re.IGNORECASE)
    if not match:
        return None
    try:
        return float(match.group(1))
    except ValueError:
        return None


def _extract_customer_id(text: str) -> str | None:
    match = re.search(r"CUST-\d{3,}", text, flags=re.IGNORECASE)
    return match.group(0).upper() if match else None


def _extract_case_id(text: str) -> str | None:
    match = re.search(r"CASE-\d{3,}", text, flags=re.IGNORECASE)
    return match.group(0).upper() if match else None
