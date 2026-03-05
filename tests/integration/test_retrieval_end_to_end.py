from __future__ import annotations

from fastapi.testclient import TestClient


def test_ingest_and_search(client: TestClient) -> None:
    ingest_response = client.post(
        "/v1/ingest/documents",
        json={
            "documents": [
                {
                    "document_id": "POL-TEST-001",
                    "title": "Manual Escalation Standard",
                    "text": (
                        "Any account freeze request must be escalated to supervisor approval. "
                        "Service agents may only add internal notes."
                    ),
                    "metadata": {"policy_family": "operations"},
                }
            ]
        },
    )
    assert ingest_response.status_code == 200

    search_response = client.post(
        "/v1/retrieval/search",
        json={
            "query": "When should account freeze requests be escalated?",
            "top_k": 5,
            "filters": {},
        },
    )
    assert search_response.status_code == 200
    payload = search_response.json()
    assert len(payload["results"]) >= 1
    assert any(item["document_id"] == "POL-TEST-001" for item in payload["results"])
