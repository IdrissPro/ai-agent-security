from __future__ import annotations

from src.retrieval.fusion import reciprocal_rank_fusion


def test_rrf_prefers_items_present_in_multiple_rankings() -> None:
    result = reciprocal_rank_fusion(
        ranked_lists=[
            [("a", 0.9), ("b", 0.8), ("c", 0.7)],
            [("b", 0.95), ("a", 0.6), ("d", 0.5)],
        ],
        top_k=3,
    )
    ordered = [item.chunk_id for item in result]
    assert ordered[0] in {"a", "b"}
    assert "a" in ordered and "b" in ordered
