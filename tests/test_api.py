from fastapi.testclient import TestClient

from ingestion.main import app


client = TestClient(app)
TRANSACTION = {
    "transaction_id": "00000000-0000-0000-0000-000000000001",
    "customer_id": "00000000-0000-0000-0000-000000000002",
    "merchant_id": "00000000-0000-0000-0000-000000000003",
    "amount": "12.50",
    "currency": "USD",
    "event_timestamp": "2025-01-01T10:00:00Z",
    "status": "succeeded",
}


def test_health_endpoint() -> None:
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_ingestion_validates_and_accepts_transaction(monkeypatch) -> None:
    monkeypatch.setattr("ingestion.main.save_raw_transaction", lambda transaction: True)
    response = client.post("/transactions", json=TRANSACTION)
    assert response.status_code == 202
    assert response.json()["status"] == "accepted"


def test_ingestion_rejects_invalid_amount() -> None:
    response = client.post("/transactions", json={**TRANSACTION, "amount": "-1"})
    assert response.status_code == 422


def test_ingestion_reports_duplicate_as_ignored(monkeypatch) -> None:
    monkeypatch.setattr("ingestion.main.save_raw_transaction", lambda transaction: False)
    response = client.post("/transactions", json=TRANSACTION)
    assert response.status_code == 202
    assert response.json()["status"] == "duplicate_ignored"
