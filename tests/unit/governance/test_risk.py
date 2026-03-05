from __future__ import annotations

from src.domain.enums import ActionType, RiskLevel
from src.governance.risk import RiskClassifier


def test_monetary_action_is_high_risk() -> None:
    classifier = RiskClassifier()
    risk = classifier.classify(
        action_type=ActionType.MONETARY_OPERATION,
        tool_name="action_simulator",
        payload={"amount": 10.0},
    )
    assert risk.level == RiskLevel.HIGH


def test_internal_note_with_pii_is_medium_risk() -> None:
    classifier = RiskClassifier()
    risk = classifier.classify(
        action_type=ActionType.INTERNAL_NOTE,
        tool_name="case_note_tool",
        payload={"email": "user@example.com"},
    )
    assert risk.level == RiskLevel.MEDIUM
