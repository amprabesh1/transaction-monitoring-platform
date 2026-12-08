from fastapi import FastAPI, status

from ingestion.database import save_raw_transaction
from ingestion.schemas import TransactionIn

app = FastAPI(
    title="Transaction Monitoring Data Platform",
    description="Starter API for accepting synthetic payment transaction events.",
    version="0.1.0",
)


@app.get("/health")
def health_check() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/transactions", status_code=status.HTTP_202_ACCEPTED)
def ingest_transaction(transaction: TransactionIn) -> dict[str, str]:
    inserted = save_raw_transaction(transaction)
    return {
        "transaction_id": str(transaction.transaction_id),
        "status": "accepted" if inserted else "duplicate_ignored",
    }


# TODO: Add authentication, rate limiting, and batch ingestion before exposing publicly.
