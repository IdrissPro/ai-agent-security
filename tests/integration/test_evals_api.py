from __future__ import annotations

from fastapi.testclient import TestClient


def test_eval_run_endpoint(client: TestClient) -> None:
    response = client.post("/v1/evals/run", json={"max_cases": 3})
    assert response.status_code == 200
    payload = response.json()
    assert "eval_run_id" in payload
    assert len(payload["metrics"]) >= 1
