from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, status

from src.agent.runtime import AgentRuntime
from src.app.api.deps import get_agent_runtime, get_auth_context, get_replay_service, get_run_store
from src.domain.schemas import AgentRunRequest, AgentRunResponse, AuthContext
from src.observability.replay import ReplayService
from src.observability.run_store import RunStore

router = APIRouter(prefix="/v1/agent", tags=["agent"])


@router.post("/runs", response_model=AgentRunResponse)
def create_run(
    request: AgentRunRequest,
    runtime: AgentRuntime = Depends(get_agent_runtime),
    auth: AuthContext = Depends(get_auth_context),
) -> AgentRunResponse:
    return runtime.run(request, auth)


@router.get("/runs/{run_id}")
def get_run(
    run_id: str,
    run_store: RunStore = Depends(get_run_store),
) -> dict[str, object]:
    record = run_store.get(run_id)
    if record is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Run not found")
    return {
        "run_id": record.run_id,
        "created_at": record.created_at.isoformat(),
        "request": record.request,
        "response": record.response,
        "trace": record.trace,
    }


@router.get("/runs/{run_id}/replay")
def replay_run(
    run_id: str,
    replay: ReplayService = Depends(get_replay_service),
) -> dict[str, object]:
    payload = replay.replay_payload(run_id)
    if payload is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Run not found")
    return payload
