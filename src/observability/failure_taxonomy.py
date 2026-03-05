from __future__ import annotations

from enum import StrEnum


class FailureCode(StrEnum):
    PROMPT_INJECTION_BLOCKED = "prompt_injection_blocked"
    TOOL_VALIDATION_ERROR = "tool_validation_error"
    TOOL_PERMISSION_DENIED = "tool_permission_denied"
    APPROVAL_REQUIRED = "approval_required"
    LOW_CONFIDENCE_ABSTAIN = "low_confidence_abstain"
    UNKNOWN = "unknown"
