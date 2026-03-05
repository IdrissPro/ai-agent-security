from __future__ import annotations


class DomainError(Exception):
    """Base class for controlled domain-level exceptions."""


class UnauthorizedToolError(DomainError):
    pass


class InjectionDetectedError(DomainError):
    pass


class ApprovalRequiredError(DomainError):
    pass


class ValidationError(DomainError):
    pass


class NotFoundError(DomainError):
    pass
