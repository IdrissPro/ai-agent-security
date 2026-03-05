from __future__ import annotations

from pydantic import BaseModel, Field

from src.domain.enums import ActionType
from src.tools.base import Tool, ToolSpec


class FeeInterestArgs(BaseModel):
    principal: float = Field(gt=0)
    annual_rate_pct: float = Field(ge=0)
    days: int = Field(gt=0)
    fee_pct: float = Field(default=0.0, ge=0)


class FeeInterestCalculatorTool(Tool):
    spec = ToolSpec(
        name="fee_interest_calculator",
        description="Calculate accrued interest and fee estimate for customer support scenarios.",
        action_type=ActionType.READ,
        args_model=FeeInterestArgs,
    )

    def run(self, arguments: BaseModel) -> dict[str, object]:
        args = FeeInterestArgs.model_validate(arguments.model_dump())
        interest = args.principal * (args.annual_rate_pct / 100.0) * (args.days / 365.0)
        fee = args.principal * (args.fee_pct / 100.0)
        total = args.principal + interest + fee
        return {
            "principal": round(args.principal, 2),
            "interest": round(interest, 2),
            "fee": round(fee, 2),
            "total_estimate": round(total, 2),
        }
