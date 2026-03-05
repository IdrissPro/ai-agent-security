from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, status

from src.app.api.deps import get_approval_service, get_audit_service, get_auth_context
from src.domain.enums import EventType
from src.domain.schemas import (
    ApprovalDecisionRequest,
    ApprovalDecisionResponse,
    AuditEvent,
    AuthContext,
)
from src.governance.approval import ApprovalService
from src.governance.audit import AuditLogService

router = APIRouter(prefix="/v1/approvals", tags=["approvals"])


@router.get("/pending")
def list_pending_approvals(
    service: ApprovalService = Depends(get_approval_service),
) -> list[dict[str, object]]:
    return [item.model_dump(mode="json") for item in service.list_pending()]


@router.post("/{approval_id}/decision", response_model=ApprovalDecisionResponse)
def decide_approval(
    approval_id: str,
    request: ApprovalDecisionRequest,
    auth: AuthContext = Depends(get_auth_context),
    service: ApprovalService = Depends(get_approval_service),
    audit: AuditLogService = Depends(get_audit_service),
) -> ApprovalDecisionResponse:
    try:
        response = service.decide(
            approval_id=approval_id,
            reviewer_id=request.reviewer_id,
            reviewer_role=auth.role,
            decision=request.decision,
            reason=request.reason,
        )
    except KeyError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
    except PermissionError as exc:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(exc)) from exc

    approval = service.get(approval_id)
    audit.log(
        AuditEvent(
            event_type=EventType.APPROVAL_DECIDED,
            run_id=approval.run_id if approval else None,
            actor_id=auth.user_id,
            actor_role=auth.role,
            resource="approval",
            action=request.decision,
            result=response.status.value,
            metadata={"approval_id": approval_id, "reason": request.reason},
        )
    )
    return response
