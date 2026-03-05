from __future__ import annotations

from datetime import datetime

from src.domain.enums import ApprovalStatus, Role
from src.domain.schemas import (
    ApprovalDecisionResponse,
    ApprovalRequestRecord,
)


class ApprovalService:
    def __init__(self) -> None:
        self._requests: dict[str, ApprovalRequestRecord] = {}

    def create_request(self, request: ApprovalRequestRecord) -> ApprovalRequestRecord:
        self._requests[request.approval_id] = request
        return request

    def get(self, approval_id: str) -> ApprovalRequestRecord | None:
        return self._requests.get(approval_id)

    def list_pending(self) -> list[ApprovalRequestRecord]:
        return [item for item in self._requests.values() if item.status == ApprovalStatus.PENDING]

    def decide(
        self,
        approval_id: str,
        reviewer_id: str,
        reviewer_role: Role,
        decision: str,
        reason: str,
    ) -> ApprovalDecisionResponse:
        request = self._requests.get(approval_id)
        if request is None:
            raise KeyError(f"Approval request not found: {approval_id}")
        if request.status != ApprovalStatus.PENDING:
            raise ValueError(f"Approval request {approval_id} is already finalized.")
        if reviewer_role not in {Role.SUPERVISOR, Role.PLATFORM_ADMIN}:
            raise PermissionError("Reviewer role is not allowed to approve high-risk actions.")

        status = ApprovalStatus.APPROVED if decision == "approve" else ApprovalStatus.DENIED
        updated = request.model_copy(
            update={
                "status": status,
                "reviewed_by": reviewer_id,
                "reviewed_at": datetime.utcnow(),
                "decision_reason": reason,
            }
        )
        self._requests[approval_id] = updated
        return ApprovalDecisionResponse(
            approval_id=approval_id,
            status=status,
            reviewed_by=reviewer_id,
            reviewed_at=updated.reviewed_at or datetime.utcnow(),
            reason=reason,
        )
