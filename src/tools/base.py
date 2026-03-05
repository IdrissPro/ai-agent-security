from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Any

from pydantic import BaseModel

from src.domain.enums import ActionType


@dataclass(frozen=True)
class ToolSpec:
    name: str
    description: str
    action_type: ActionType
    args_model: type[BaseModel]


class Tool(ABC):
    spec: ToolSpec

    def validate_args(self, arguments: dict[str, Any]) -> BaseModel:
        return self.spec.args_model.model_validate(arguments)

    @abstractmethod
    def run(self, arguments: BaseModel) -> dict[str, Any]:
        raise NotImplementedError
