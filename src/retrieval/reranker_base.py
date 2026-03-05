from __future__ import annotations

from typing import Protocol

from src.domain.schemas import RetrievalHit


class Reranker(Protocol):
    def rerank(self, query: str, hits: list[RetrievalHit]) -> list[RetrievalHit]:
        """Reorder candidate hits."""
