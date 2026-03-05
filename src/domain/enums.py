from __future__ import annotations

from enum import StrEnum


class Role(StrEnum):
    SERVICE_AGENT = "service_agent"
    SENIOR_AGENT = "senior_agent"
    COMPLIANCE_ANALYST = "compliance_analyst"
    SUPERVISOR = "supervisor"
    PLATFORM_ADMIN = "platform_admin"


class RiskLevel(StrEnum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


class ActionType(StrEnum):
    READ = "read"
    INTERNAL_NOTE = "internal_note"
    CUSTOMER_PROFILE_UPDATE = "customer_profile_update"
    MONETARY_OPERATION = "monetary_operation"
    ACCOUNT_RESTRICTION = "account_restriction"


class ApprovalStatus(StrEnum):
    PENDING = "pending"
    APPROVED = "approved"
    DENIED = "denied"


class EventType(StrEnum):
    RUN_STARTED = "run_started"
    INJECTION_BLOCKED = "injection_blocked"
    RETRIEVAL_COMPLETED = "retrieval_completed"
    TOOL_CALLED = "tool_called"
    TOOL_FAILED = "tool_failed"
    APPROVAL_REQUESTED = "approval_requested"
    APPROVAL_DECIDED = "approval_decided"
    RUN_COMPLETED = "run_completed"
