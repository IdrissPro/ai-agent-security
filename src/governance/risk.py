from __future__ import annotations

from collections.abc import Mapping

from src.core.config import load_yaml_config
from src.domain.enums import ActionType, RiskLevel
from src.domain.schemas import RiskAssessment


class RiskClassifier:
    def __init__(self, config_path: str = "configs/governance.yaml") -> None:
        data = load_yaml_config(config_path)
        risk_rules = data.get("risk_rules", {})
        self._high_keywords = set(str(item).lower() for item in risk_rules.get("high_keywords", []))
        self._pii_fields = set(str(item).lower() for item in risk_rules.get("pii_fields", []))

    def classify(
        self,
        action_type: ActionType,
        tool_name: str | None,
        payload: Mapping[str, object] | None = None,
    ) -> RiskAssessment:
        payload_dict = dict(payload or {})
        reasons: list[str] = []

        if action_type in {
            ActionType.MONETARY_OPERATION,
            ActionType.ACCOUNT_RESTRICTION,
            ActionType.CUSTOMER_PROFILE_UPDATE,
        }:
            reasons.append(f"action_type={action_type.value} is regulated high-risk")
            return RiskAssessment(level=RiskLevel.HIGH, reasons=reasons)

        if tool_name:
            lowered_tool = tool_name.lower()
            if any(keyword in lowered_tool for keyword in self._high_keywords):
                reasons.append(f"tool_name={tool_name} matched high-risk keyword")
                return RiskAssessment(level=RiskLevel.HIGH, reasons=reasons)

        for key, value in payload_dict.items():
            if key.lower() in self._pii_fields and value not in (None, ""):
                reasons.append(f"payload contains pii field {key}")
            if key.lower() == "amount":
                amount = _safe_to_float(value)
                if amount is not None and amount >= 1000:
                    reasons.append("amount >= 1000 threshold")
                    return RiskAssessment(level=RiskLevel.HIGH, reasons=reasons)

        if action_type == ActionType.INTERNAL_NOTE and reasons:
            return RiskAssessment(level=RiskLevel.MEDIUM, reasons=reasons)
        if reasons:
            return RiskAssessment(level=RiskLevel.MEDIUM, reasons=reasons)
        return RiskAssessment(level=RiskLevel.LOW, reasons=["no elevated risk signals"])


def _safe_to_float(value: object) -> float | None:
    try:
        return float(value)  # type: ignore[arg-type]
    except (TypeError, ValueError):
        return None
