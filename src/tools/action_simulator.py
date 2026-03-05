from __future__ import annotations

from pydantic import BaseModel, Field

from src.domain.enums import ActionType
from src.tools.base import Tool, ToolSpec


class ActionSimulationArgs(BaseModel):
    action: str = Field(min_length=3)
    customer_id: str | None = None
    amount: float | None = None
    rationale: str = Field(min_length=3)


class ActionSimulatorTool(Tool):
    spec = ToolSpec(
        name="action_simulator",
        description="Simulate high-risk actions without side effects for approval workflows.",
        action_type=ActionType.MONETARY_OPERATION,
        args_model=ActionSimulationArgs,
    )

    def run(self, arguments: BaseModel) -> dict[str, object]:
        args = ActionSimulationArgs.model_validate(arguments.model_dump())
        return {
            "simulated": True,
            "action": args.action,
            "customer_id": args.customer_id,
            "amount": args.amount,
            "rationale": args.rationale,
            "message": "Simulation only. No external system state changed.",
        }
