from __future__ import annotations

import hashlib
from typing import Any

from src.core.config import Settings
from src.retrieval.embedder_base import Embedder


class OpenAICompatibleEmbedder(Embedder):
    """
    OpenAI-compatible embedding client with deterministic fallback.
    Fallback mode keeps local tests runnable without external credentials.
    """

    def __init__(self, settings: Settings) -> None:
        self._settings = settings
        self._client: Any | None = None

        if settings.openai_api_key:
            try:
                from openai import OpenAI  # type: ignore

                self._client = OpenAI(api_key=settings.openai_api_key)
            except Exception:
                self._client = None

    def embed_texts(self, texts: list[str]) -> list[list[float]]:
        if self._client is None:
            return [self._deterministic_vector(text) for text in texts]

        response = self._client.embeddings.create(  # type: ignore[union-attr]
            model=self._settings.openai_embedding_model,
            input=texts,
        )
        return [list(item.embedding) for item in response.data]

    @staticmethod
    def _deterministic_vector(text: str, dims: int = 48) -> list[float]:
        digest = hashlib.sha256(text.encode("utf-8")).digest()
        values: list[float] = []
        for idx in range(dims):
            byte = digest[idx % len(digest)]
            values.append((byte / 127.5) - 1.0)
        return values
