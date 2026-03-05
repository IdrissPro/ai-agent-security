from __future__ import annotations

from fastapi import Header, HTTPException, status

from src.domain.enums import Role
from src.domain.schemas import AuthContext


def parse_role(value: str) -> Role:
    try:
        return Role(value)
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid role: {value}",
        ) from exc


def get_auth_context(
    x_user_id: str = Header(default="demo-user"),
    x_role: str = Header(default=Role.SERVICE_AGENT.value),
) -> AuthContext:
    role = parse_role(x_role)
    return AuthContext(user_id=x_user_id, role=role, permissions=[])
