from __future__ import annotations

import re

from src.domain.schemas import RetrievalHit


def simple_groundedness_judge(answer: str, citations: list[RetrievalHit]) -> float:
    if not citations:
        return 0.0
    answer_tokens = set(_tokenize(answer))
    citation_tokens = set()
    for hit in citations:
        citation_tokens.update(_tokenize(hit.text))
    if not answer_tokens:
        return 0.0
    overlap = answer_tokens.intersection(citation_tokens)
    return min(1.0, len(overlap) / max(1, len(answer_tokens)))


def _tokenize(text: str) -> list[str]:
    return re.findall(r"[a-zA-Z0-9_]+", text.lower())
