from __future__ import annotations

from fastapi import APIRouter, Depends, Query

from src.app.api.deps import get_audit_service
from src.governance.audit import AuditLogService

router = APIRouter(prefix="/v1/audit", tags=["audit"])


@router.get("/events")
def list_audit_events(
    run_id: str | None = Query(default=None),
    audit: AuditLogService = Depends(get_audit_service),
) -> list[dict[str, object]]:
    return [event.model_dump(mode="json") for event in audit.list_events(run_id=run_id)]
