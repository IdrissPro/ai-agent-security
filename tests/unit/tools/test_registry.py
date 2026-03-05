from __future__ import annotations

import pytest

from src.domain.enums import Role
from src.domain.errors import ValidationError
from src.domain.schemas import AuthContext
from src.governance.audit import AuditLogService
from src.governance.rbac import RBACPolicy
from src.tools.fee_interest_calculator import FeeInterestCalculatorTool
from src.tools.registry import ToolRegistry


def test_registry_executes_tool_for_authorized_role() -> None:
    registry = ToolRegistry()
    registry.register(FeeInterestCalculatorTool())
    auth = AuthContext(user_id="u1", role=Role.SERVICE_AGENT)
    result = registry.execute(
        tool_name="fee_interest_calculator",
        arguments={"principal": 1000, "annual_rate_pct": 3.0, "days": 30},
        auth=auth,
        rbac=RBACPolicy(),
        audit=AuditLogService(),
        run_id="run-1",
    )
    assert result.ok is True
    assert "total_estimate" in result.data


def test_registry_blocks_unknown_tool() -> None:
    registry = ToolRegistry()
    auth = AuthContext(user_id="u1", role=Role.SERVICE_AGENT)
    with pytest.raises(ValidationError):
        registry.execute(
            tool_name="missing_tool",
            arguments={},
            auth=auth,
            rbac=RBACPolicy(),
            audit=AuditLogService(),
            run_id="run-2",
        )
