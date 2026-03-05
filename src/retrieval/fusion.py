from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class FusionMatch:
    chunk_id: str
    score: float


def reciprocal_rank_fusion(
    ranked_lists: list[list[tuple[str, float]]],
    rrf_k: int = 60,
    top_k: int = 5,
) -> list[FusionMatch]:
    fused_scores: dict[str, float] = {}
    for ranked in ranked_lists:
        for rank, (chunk_id, _raw_score) in enumerate(ranked, start=1):
            fused_scores[chunk_id] = fused_scores.get(chunk_id, 0.0) + (1.0 / (rrf_k + rank))
    fused = [
        FusionMatch(chunk_id=chunk_id, score=score) for chunk_id, score in fused_scores.items()
    ]
    fused.sort(key=lambda item: item.score, reverse=True)
    return fused[:top_k]
