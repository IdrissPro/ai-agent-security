from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from src.domain.enums import EventType, RiskLevel
from src.domain.schemas import ApprovalRequestRecord, AuditEvent, AuthContext, RiskAssessment
from src.governance.approval import ApprovalService
from src.governance.audit import AuditLogService
from src.governance.risk import RiskClassifier


@dataclass(frozen=True)
class RoutingDecision:
    can_execute: bool
    risk: RiskAssessment
    approval_id: str | None = None


class PolicyRouter:
    def __init__(
        self,
        risk_classifier: RiskClassifier,
        approvals: ApprovalService,
        audit: AuditLogService,
    ) -> None:
        self._risk_classifier = risk_classifier
        self._approvals = approvals
        self._audit = audit

    def evaluate(
        self,
        auth: AuthContext,
        run_id: str,
        action_type: Any,
        tool_name: str | None,
        payload: dict[str, Any],
    ) -> RoutingDecision:
        risk = self._risk_classifier.classify(
            action_type=action_type, tool_name=tool_name, payload=payload
        )
        if risk.level == RiskLevel.HIGH:
            approval = self._approvals.create_request(
                ApprovalRequestRecord(
                    run_id=run_id,
                    requested_by=auth.user_id,
                    requested_role=auth.role,
                    action_type=action_type,
                    tool_name=tool_name,
                    payload=payload,
                    risk_level=risk.level,
                )
            )
            self._audit.log(
                AuditEvent(
                    event_type=EventType.APPROVAL_REQUESTED,
                    run_id=run_id,
                    actor_id=auth.user_id,
                    actor_role=auth.role,
                    resource=tool_name or "none",
                    action="route_for_approval",
                    result="approval_required",
                    metadata={"approval_id": approval.approval_id, "risk_reasons": risk.reasons},
                )
            )
            return RoutingDecision(can_execute=False, risk=risk, approval_id=approval.approval_id)
        return RoutingDecision(can_execute=True, risk=risk, approval_id=None)
