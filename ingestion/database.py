from psycopg import connect

from config.settings import settings
from ingestion.schemas import TransactionIn


def save_raw_transaction(transaction: TransactionIn, raw_payload: str) -> bool:
    """Persist the validated request and return false for an existing ID."""
    with connect(
        host=settings.database_host,
        port=settings.database_port,
        dbname=settings.database_name,
        user=settings.database_user,
        **{"password": settings.database_password},
    ) as connection:
        row = connection.execute(
            """
            INSERT INTO raw_transactions (transaction_id, payload, payload_text)
            VALUES (%s, %s::jsonb, %s)
            ON CONFLICT (transaction_id) DO NOTHING
            RETURNING transaction_id
            """,
            (transaction.transaction_id, raw_payload, raw_payload),
        ).fetchone()
    return row is not None
