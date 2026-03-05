from __future__ import annotations

import pytest

from src.retrieval.chunking import chunk_text


def test_chunk_text_with_overlap() -> None:
    text = "a" * 1000
    chunks = chunk_text(text, chunk_size=300, overlap=50)
    assert len(chunks) >= 4
    assert chunks[0][-50:] == chunks[1][:50]


def test_chunk_text_invalid_overlap() -> None:
    with pytest.raises(ValueError):
        chunk_text("hello", chunk_size=100, overlap=100)
