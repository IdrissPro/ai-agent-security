from __future__ import annotations

from dataclasses import dataclass
from math import sqrt


@dataclass(frozen=True)
class VectorMatch:
    chunk_id: str
    score: float


class InMemoryVectorIndex:
    def __init__(self) -> None:
        self._vectors: dict[str, list[float]] = {}

    def upsert(self, chunk_id: str, vector: list[float]) -> None:
        self._vectors[chunk_id] = vector

    def bulk_upsert(self, entries: dict[str, list[float]]) -> None:
        self._vectors.update(entries)

    def search(self, query_vector: list[float], top_k: int = 5) -> list[VectorMatch]:
        scored: list[VectorMatch] = []
        for chunk_id, vector in self._vectors.items():
            score = cosine_similarity(query_vector, vector)
            scored.append(VectorMatch(chunk_id=chunk_id, score=score))
        scored.sort(key=lambda item: item.score, reverse=True)
        return scored[:top_k]


def cosine_similarity(a: list[float], b: list[float]) -> float:
    if len(a) != len(b):
        raise ValueError("Vector length mismatch.")
    dot = sum(x * y for x, y in zip(a, b, strict=True))
    norm_a = sqrt(sum(x * x for x in a))
    norm_b = sqrt(sum(y * y for y in b))
    if norm_a == 0 or norm_b == 0:
        return 0.0
    return dot / (norm_a * norm_b)
