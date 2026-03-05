from __future__ import annotations

import sqlite3
from typing import Any

from pydantic import BaseModel, Field

from src.domain.enums import ActionType
from src.tools.base import Tool, ToolSpec


class SQLReadArgs(BaseModel):
    query: str = Field(min_length=8)


class SQLReadTool(Tool):
    spec = ToolSpec(
        name="sql_read_tool",
        description="Execute read-only SQL against mock banking operational data.",
        action_type=ActionType.READ,
        args_model=SQLReadArgs,
    )

    def __init__(self) -> None:
        self._connection = sqlite3.connect(":memory:")
        self._connection.row_factory = sqlite3.Row
        self._seed_data()

    def _seed_data(self) -> None:
        cursor = self._connection.cursor()
        cursor.executescript(
            """
            CREATE TABLE customers (
                customer_id TEXT PRIMARY KEY,
                full_name TEXT NOT NULL,
                risk_tier TEXT NOT NULL,
                kyc_status TEXT NOT NULL
            );
            INSERT INTO customers VALUES
                ('CUST-001', 'Alex Morgan', 'medium', 'verified'),
                ('CUST-002', 'Jordan Lee', 'high', 'pending_review');

            CREATE TABLE cases (
                case_id TEXT PRIMARY KEY,
                customer_id TEXT NOT NULL,
                status TEXT NOT NULL,
                owner_team TEXT NOT NULL
            );
            INSERT INTO cases VALUES
                ('CASE-100', 'CUST-001', 'open', 'service_ops'),
                ('CASE-200', 'CUST-002', 'open', 'aml_review');
            """
        )
        self._connection.commit()

    def run(self, arguments: BaseModel) -> dict[str, Any]:
        args = SQLReadArgs.model_validate(arguments.model_dump())
        query = args.query.strip().lower()
        if not query.startswith("select "):
            raise ValueError("Only SELECT statements are allowed.")
        if ";" in query and not query.endswith(";"):
            raise ValueError("Only one SQL statement is allowed.")

        cursor = self._connection.execute(args.query)
        rows = [dict(row) for row in cursor.fetchall()]
        return {"row_count": len(rows), "rows": rows}
