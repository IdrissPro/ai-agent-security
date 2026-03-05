from __future__ import annotations

from typing import Any

from src.observability.run_store import RunStore


class ReplayService:
    def __init__(self, run_store: RunStore) -> None:
        self._run_store = run_store

    def replay_payload(self, run_id: str) -> dict[str, Any] | None:
        record = self._run_store.get(run_id)
        if record is None:
            return None
        return {
            "run_id": record.run_id,
            "request": record.request,
            "response": record.response,
            "trace": record.trace,
            "created_at": record.created_at.isoformat(),
        }
