from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, status

from src.app.api.deps import get_auth_context, get_eval_runner
from src.domain.schemas import AuthContext, EvalRunRequest, EvalRunResponse
from src.evals.runner import EvalRunner

router = APIRouter(prefix="/v1/evals", tags=["evals"])


@router.post("/run", response_model=EvalRunResponse)
def run_evals(
    request: EvalRunRequest,
    auth: AuthContext = Depends(get_auth_context),
    runner: EvalRunner = Depends(get_eval_runner),
) -> EvalRunResponse:
    return runner.run(request, auth=auth)


@router.get("/runs/{eval_run_id}", response_model=EvalRunResponse)
def get_eval_run(
    eval_run_id: str,
    runner: EvalRunner = Depends(get_eval_runner),
) -> EvalRunResponse:
    result = runner.get(eval_run_id)
    if result is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Eval run not found")
    return result
