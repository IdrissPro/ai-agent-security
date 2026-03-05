from __future__ import annotations

from fastapi import APIRouter, Depends

from src.app.api.deps import get_retrieval_service
from src.domain.schemas import SearchRequest, SearchResponse
from src.retrieval.ingest import RetrievalService

router = APIRouter(prefix="/v1/retrieval", tags=["retrieval"])


@router.post("/search", response_model=SearchResponse)
def search_documents(
    request: SearchRequest,
    retrieval: RetrievalService = Depends(get_retrieval_service),
) -> SearchResponse:
    return retrieval.search(request)
