from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from src.app.api import deps
from src.app.main import app


@pytest.fixture(autouse=True)
def reset_singletons() -> None:
    deps.get_retrieval_service.cache_clear()
    deps.get_audit_service.cache_clear()
    deps.get_approval_service.cache_clear()
    deps.get_rbac_policy.cache_clear()
    deps.get_risk_classifier.cache_clear()
    deps.get_run_store.cache_clear()
    deps.get_policy_router.cache_clear()
    deps.get_tool_registry.cache_clear()
    deps.get_agent_runtime.cache_clear()
    deps.get_eval_runner.cache_clear()
    deps.get_replay_service.cache_clear()


@pytest.fixture
def client() -> TestClient:
    return TestClient(app)
