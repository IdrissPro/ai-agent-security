from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, Field

from src.domain.enums import ActionType
from src.tools.base import Tool, ToolSpec


class CaseNoteArgs(BaseModel):
    case_id: str = Field(min_length=4)
    note: str = Field(min_length=3, max_length=1000)
    author_id: str = Field(min_length=2)


class CaseNoteTool(Tool):
    spec = ToolSpec(
        name="case_note_tool",
        description="Add internal note to a mock case record.",
        action_type=ActionType.INTERNAL_NOTE,
        args_model=CaseNoteArgs,
    )

    def __init__(self) -> None:
        self._notes: dict[str, list[dict[str, str]]] = {}

    def run(self, arguments: BaseModel) -> dict[str, object]:
        args = CaseNoteArgs.model_validate(arguments.model_dump())
        notes = self._notes.setdefault(args.case_id, [])
        entry = {
            "note": args.note,
            "author_id": args.author_id,
            "created_at": datetime.utcnow().isoformat(),
        }
        notes.append(entry)
        return {"case_id": args.case_id, "notes_count": len(notes), "last_note": entry}
