from __future__ import annotations

from pydantic import BaseModel, Field

from src.domain.enums import ActionType
from src.domain.schemas import SearchRequest
from src.retrieval.ingest import RetrievalService
from src.tools.base import Tool, ToolSpec


class PolicyLookupArgs(BaseModel):
    query: str = Field(min_length=3)
    top_k: int = Field(default=5, ge=1, le=10)
    filters: dict[str, str] = Field(default_factory=dict)


class PolicyLookupTool(Tool):
    spec = ToolSpec(
        name="policy_lookup",
        description="Retrieve relevant internal banking policies and SOP sections.",
        action_type=ActionType.READ,
        args_model=PolicyLookupArgs,
    )

    def __init__(self, retrieval: RetrievalService) -> None:
        self._retrieval = retrieval

    def run(self, arguments: BaseModel) -> dict[str, object]:
        args = PolicyLookupArgs.model_validate(arguments.model_dump())
        response = self._retrieval.search(
            SearchRequest(query=args.query, top_k=args.top_k, filters=args.filters)
        )
        return {"hits": [item.model_dump() for item in response.results], "query": args.query}
