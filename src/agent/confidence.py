from __future__ import annotations

from src.domain.schemas import RetrievalHit


def estimate_grounding_confidence(hits: list[RetrievalHit]) -> float:
    if not hits:
        return 0.0
    top = hits[0].score
    avg = sum(hit.score for hit in hits[:3]) / min(len(hits), 3)
    confidence = (0.65 * top) + (0.35 * avg)
    return max(0.0, min(1.0, confidence))
