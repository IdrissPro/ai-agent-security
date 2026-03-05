from __future__ import annotations

from dataclasses import dataclass
from uuid import uuid4

from src.domain.schemas import (
    IngestedDocument,
    IngestRequest,
    IngestResponse,
    RetrievalHit,
    SearchRequest,
    SearchResponse,
)
from src.retrieval.chunking import chunk_text
from src.retrieval.embedder_base import Embedder
from src.retrieval.fusion import reciprocal_rank_fusion
from src.retrieval.keyword_fts import InMemoryKeywordIndex
from src.retrieval.metadata import extract_metadata
from src.retrieval.vector_index import InMemoryVectorIndex


@dataclass(frozen=True)
class StoredDocument:
    document_id: str
    title: str
    source: str
    text: str
    metadata: dict[str, str | int | float | bool]


@dataclass(frozen=True)
class StoredChunk:
    chunk_id: str
    document_id: str
    title: str
    text: str
    metadata: dict[str, str | int | float | bool]


class RetrievalService:
    def __init__(
        self,
        embedder: Embedder,
        chunk_size: int = 600,
        overlap: int = 120,
        vector_k: int = 8,
        keyword_k: int = 8,
        final_k: int = 5,
        rrf_k: int = 60,
    ) -> None:
        self._embedder = embedder
        self._chunk_size = chunk_size
        self._overlap = overlap
        self._vector_k = vector_k
        self._keyword_k = keyword_k
        self._final_k = final_k
        self._rrf_k = rrf_k

        self._documents: dict[str, StoredDocument] = {}
        self._chunks: dict[str, StoredChunk] = {}
        self._vector_index = InMemoryVectorIndex()
        self._keyword_index = InMemoryKeywordIndex()

    def ingest_documents(self, request: IngestRequest) -> IngestResponse:
        ingested: list[IngestedDocument] = []
        for document in request.documents:
            document_id = document.document_id or str(uuid4())
            metadata = extract_metadata(document.text, document.metadata)
            metadata["source"] = document.source
            stored_doc = StoredDocument(
                document_id=document_id,
                title=document.title,
                source=document.source,
                text=document.text,
                metadata=metadata,
            )
            self._documents[document_id] = stored_doc

            chunks = chunk_text(document.text, self._chunk_size, self._overlap)
            vectors = self._embedder.embed_texts(chunks)
            for idx, (chunk_text_value, vector) in enumerate(zip(chunks, vectors, strict=True)):
                chunk_id = f"{document_id}:{idx}"
                chunk_meta: dict[str, str | int | float | bool] = dict(metadata)
                chunk_meta["chunk_position"] = idx
                chunk = StoredChunk(
                    chunk_id=chunk_id,
                    document_id=document_id,
                    title=document.title,
                    text=chunk_text_value,
                    metadata=chunk_meta,
                )
                self._chunks[chunk_id] = chunk
                self._vector_index.upsert(chunk_id, vector)
                self._keyword_index.upsert(chunk_id, chunk_text_value)

            ingested.append(
                IngestedDocument(
                    document_id=document_id,
                    title=document.title,
                    chunk_count=len(chunks),
                )
            )

        return IngestResponse(
            ingest_job_id=str(uuid4()),
            document_count=len(ingested),
            ingested=ingested,
        )

    def search(self, request: SearchRequest) -> SearchResponse:
        if not self._chunks:
            return SearchResponse(query=request.query, results=[])

        query_vector = self._embedder.embed_texts([request.query])[0]
        vector_ranked = self._vector_index.search(
            query_vector, top_k=max(request.top_k, self._vector_k)
        )
        keyword_ranked = self._keyword_index.search(
            request.query, top_k=max(request.top_k, self._keyword_k)
        )

        fused = reciprocal_rank_fusion(
            ranked_lists=[
                [(item.chunk_id, item.score) for item in vector_ranked],
                [(item.chunk_id, item.score) for item in keyword_ranked],
            ],
            rrf_k=self._rrf_k,
            top_k=max(request.top_k, self._final_k),
        )

        hits: list[RetrievalHit] = []
        for item in fused:
            chunk = self._chunks[item.chunk_id]
            if not self._passes_filters(chunk, request.filters):
                continue
            hits.append(
                RetrievalHit(
                    chunk_id=chunk.chunk_id,
                    document_id=chunk.document_id,
                    title=chunk.title,
                    text=chunk.text,
                    score=item.score,
                    retrieval_source="fusion",
                    metadata={str(k): v for k, v in chunk.metadata.items()},
                )
            )
            if len(hits) >= request.top_k:
                break
        return SearchResponse(query=request.query, results=hits)

    def get_documents(self) -> list[StoredDocument]:
        return list(self._documents.values())

    @staticmethod
    def _passes_filters(chunk: StoredChunk, filters: dict[str, str]) -> bool:
        for key, expected in filters.items():
            actual = chunk.metadata.get(key)
            if actual is None:
                return False
            if str(actual).lower() != str(expected).lower():
                return False
        return True
