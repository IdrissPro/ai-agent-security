from __future__ import annotations

from src.domain.schemas import AuditEvent
from src.governance.pii_redaction import redact_payload


class AuditLogService:
    def __init__(self) -> None:
        self._events: list[AuditEvent] = []

    def log(self, event: AuditEvent) -> AuditEvent:
        safe_event = event.model_copy(update={"metadata": redact_payload(event.metadata)})
        self._events.append(safe_event)
        return safe_event

    def list_events(self, run_id: str | None = None) -> list[AuditEvent]:
        if run_id is None:
            return list(self._events)
        return [event for event in self._events if event.run_id == run_id]
