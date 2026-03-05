from __future__ import annotations

from fastapi import APIRouter, Depends

from src.app.api.deps import get_retrieval_service
from src.domain.schemas import IngestRequest, IngestResponse
from src.retrieval.ingest import RetrievalService

router = APIRouter(prefix="/v1/ingest", tags=["ingest"])


@router.post("/documents", response_model=IngestResponse)
def ingest_documents(
    request: IngestRequest,
    retrieval: RetrievalService = Depends(get_retrieval_service),
) -> IngestResponse:
    return retrieval.ingest_documents(request)
