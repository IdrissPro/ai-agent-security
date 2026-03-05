from __future__ import annotations

from src.core.config import load_yaml_config
from src.domain.enums import Role


class RBACPolicy:
    def __init__(self, config_path: str = "configs/governance.yaml") -> None:
        data = load_yaml_config(config_path)
        self._role_tools = data.get("roles", {})

    def allowed_tools(self, role: Role) -> set[str]:
        role_entry = self._role_tools.get(role.value, {})
        tools = role_entry.get("tools", [])
        return set(str(tool) for tool in tools)

    def can_use_tool(self, role: Role, tool_name: str) -> bool:
        allowed = self.allowed_tools(role)
        return "*" in allowed or tool_name in allowed
