from __future__ import annotations

from time import perf_counter
from typing import Any

from pydantic import ValidationError as PydanticValidationError

from src.domain.enums import EventType
from src.domain.errors import UnauthorizedToolError, ValidationError
from src.domain.schemas import AuditEvent, AuthContext, ToolInvocationResult
from src.governance.audit import AuditLogService
from src.governance.rbac import RBACPolicy
from src.tools.base import Tool


class ToolRegistry:
    def __init__(self) -> None:
        self._tools: dict[str, Tool] = {}

    def register(self, tool: Tool) -> None:
        if tool.spec.name in self._tools:
            raise ValueError(f"Tool {tool.spec.name} is already registered.")
        self._tools[tool.spec.name] = tool

    def get(self, tool_name: str) -> Tool | None:
        return self._tools.get(tool_name)

    def list_tools(self) -> list[str]:
        return sorted(self._tools.keys())

    def execute(
        self,
        tool_name: str,
        arguments: dict[str, Any],
        auth: AuthContext,
        rbac: RBACPolicy,
        audit: AuditLogService,
        run_id: str,
    ) -> ToolInvocationResult:
        tool = self._tools.get(tool_name)
        if tool is None:
            raise ValidationError(f"Unknown tool: {tool_name}")
        if not rbac.can_use_tool(auth.role, tool_name):
            raise UnauthorizedToolError(f"Role {auth.role.value} cannot use tool {tool_name}")

        started = perf_counter()
        try:
            parsed_args = tool.validate_args(arguments)
            data = tool.run(parsed_args)
            latency_ms = int((perf_counter() - started) * 1000)
            result = ToolInvocationResult(ok=True, data=data, latency_ms=latency_ms)
            audit.log(
                AuditEvent(
                    event_type=EventType.TOOL_CALLED,
                    run_id=run_id,
                    actor_id=auth.user_id,
                    actor_role=auth.role,
                    resource=tool_name,
                    action="execute",
                    result="ok",
                    metadata={"arguments": arguments, "latency_ms": latency_ms},
                )
            )
            return result
        except PydanticValidationError as exc:
            latency_ms = int((perf_counter() - started) * 1000)
            result = ToolInvocationResult(ok=False, error=str(exc), latency_ms=latency_ms)
            audit.log(
                AuditEvent(
                    event_type=EventType.TOOL_FAILED,
                    run_id=run_id,
                    actor_id=auth.user_id,
                    actor_role=auth.role,
                    resource=tool_name,
                    action="validate",
                    result="error",
                    metadata={"arguments": arguments, "error": str(exc)},
                )
            )
            return result
        except Exception as exc:  # pragma: no cover - generic catch for tool safety boundaries
            latency_ms = int((perf_counter() - started) * 1000)
            result = ToolInvocationResult(ok=False, error=str(exc), latency_ms=latency_ms)
            audit.log(
                AuditEvent(
                    event_type=EventType.TOOL_FAILED,
                    run_id=run_id,
                    actor_id=auth.user_id,
                    actor_role=auth.role,
                    resource=tool_name,
                    action="execute",
                    result="error",
                    metadata={"arguments": arguments, "error": str(exc)},
                )
            )
            return result
