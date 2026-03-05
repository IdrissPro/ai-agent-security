from __future__ import annotations

from uuid import uuid4

import structlog
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware

from src.app.api import (
    routes_agent,
    routes_approvals,
    routes_audit,
    routes_evals,
    routes_ingest,
    routes_retrieval,
)
from src.core.config import get_settings
from src.core.logging import configure_logging
from src.core.tracing import configure_tracing


class CorrelationIdMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):  # type: ignore[override]
        correlation_id = request.headers.get("x-correlation-id", str(uuid4()))
        request.state.correlation_id = correlation_id
        response = await call_next(request)
        response.headers["x-correlation-id"] = correlation_id
        return response


settings = get_settings()
configure_logging(settings.log_level)
configure_tracing()
logger = structlog.get_logger(__name__)

app = FastAPI(title=settings.app_name, version="0.1.0")
app.add_middleware(CorrelationIdMiddleware)

app.include_router(routes_ingest.router)
app.include_router(routes_retrieval.router)
app.include_router(routes_agent.router)
app.include_router(routes_approvals.router)
app.include_router(routes_audit.router)
app.include_router(routes_evals.router)


@app.get("/healthz")
def healthz() -> dict[str, str]:
    return {"status": "ok"}


@app.exception_handler(Exception)
async def unhandled_exception_handler(_request: Request, exc: Exception) -> JSONResponse:
    logger.exception("unhandled_exception", error=str(exc))
    return JSONResponse(status_code=500, content={"detail": "Internal server error"})
