from __future__ import annotations

from typing import ClassVar

from pydantic import BaseModel, Field

from src.domain.enums import ActionType
from src.tools.base import Tool, ToolSpec


class CustomerProfileLookupArgs(BaseModel):
    customer_id: str = Field(min_length=4)


class CustomerProfileLookupTool(Tool):
    spec = ToolSpec(
        name="customer_profile_lookup",
        description="Retrieve a mock customer profile for case review workflows.",
        action_type=ActionType.READ,
        args_model=CustomerProfileLookupArgs,
    )

    _profiles: ClassVar[dict[str, dict[str, object]]] = {
        "CUST-001": {
            "customer_id": "CUST-001",
            "name": "Alex Morgan",
            "risk_tier": "medium",
            "kyc_status": "verified",
            "recent_alerts": 0,
        },
        "CUST-002": {
            "customer_id": "CUST-002",
            "name": "Jordan Lee",
            "risk_tier": "high",
            "kyc_status": "pending_review",
            "recent_alerts": 2,
        },
    }

    def run(self, arguments: BaseModel) -> dict[str, object]:
        args = CustomerProfileLookupArgs.model_validate(arguments.model_dump())
        profile = self._profiles.get(args.customer_id)
        if profile is None:
            return {"found": False, "customer_id": args.customer_id}
        return {"found": True, "profile": profile}
