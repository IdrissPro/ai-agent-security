from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import Any


@dataclass
class RunRecord:
    run_id: str
    created_at: datetime
    request: dict[str, Any]
    response: dict[str, Any]
    trace: list[dict[str, Any]]


class RunStore:
    def __init__(self) -> None:
        self._runs: dict[str, RunRecord] = {}

    def save(
        self,
        run_id: str,
        request: dict[str, Any],
        response: dict[str, Any],
        trace: list[dict[str, Any]],
    ) -> RunRecord:
        record = RunRecord(
            run_id=run_id,
            created_at=datetime.utcnow(),
            request=request,
            response=response,
            trace=trace,
        )
        self._runs[run_id] = record
        return record

    def get(self, run_id: str) -> RunRecord | None:
        return self._runs.get(run_id)

    def list_runs(self) -> list[RunRecord]:
        return sorted(self._runs.values(), key=lambda item: item.created_at, reverse=True)
