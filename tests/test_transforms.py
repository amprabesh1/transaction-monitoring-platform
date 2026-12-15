import pytest

pyspark = pytest.importorskip("pyspark")
from pyspark.sql import SparkSession

from processing.transforms import (
    aggregate_daily_transactions,
    clean_and_deduplicate,
    enrich_with_merchants,
)


@pytest.fixture(scope="module")
def spark():
    session = (
        SparkSession.builder.master("local[1]")
        .appName("transaction-monitoring-tests")
        .config("spark.ui.enabled", "false")
        .getOrCreate()
    )
    yield session
    session.stop()


def test_clean_deduplicate_enrich_and_aggregate(spark) -> None:
    transactions = spark.createDataFrame(
        [
            ("txn-1", "cust-1", "merch-1", "2025-01-01T10:00:00Z", "12.50", " usd ", " succeeded "),
            ("txn-1", "cust-1", "merch-1", "2025-01-01T11:00:00Z", "15.00", "USD", "succeeded"),
            ("txn-2", "cust-1", "merch-1", "2025-01-01T12:00:00Z", "-1.00", "USD", "failed"),
        ],
        [
            "transaction_id",
            "customer_id",
            "merchant_id",
            "event_timestamp",
            "amount",
            "currency",
            "status",
        ],
    )
    merchants = spark.createDataFrame([("merch-1", "Synthetic Shop")], ["merchant_id", "name"])

    cleaned = clean_and_deduplicate(transactions)
    enriched = enrich_with_merchants(cleaned, merchants)
    aggregate = aggregate_daily_transactions(enriched).first()

    assert cleaned.count() == 1
    assert cleaned.first()["amount"] == 15
    assert enriched.first()["name"] == "Synthetic Shop"
    assert aggregate["transaction_count"] == 1
    assert float(aggregate["total_amount"]) == 15


def test_cleaning_rejects_bad_schema_and_uses_utc_dates(spark) -> None:
    transactions = spark.createDataFrame(
        [
            ("txn-1", "cust-1", "merch-1", "2025-01-01T00:30:00+02:00", "1.25", "USD", "succeeded"),
            ("txn-2", "cust-1", "merch-1", "2025-01-01T01:00:00Z", "1.234", "USD", "succeeded"),
            ("txn-3", "cust-1", "merch-1", "2025-01-01T01:00:00Z", "2.00", "US$", "succeeded"),
            ("txn-4", "cust-1", "merch-1", "2025-01-01T01:00:00Z", "2.00", "USD", "unknown"),
        ],
        [
            "transaction_id",
            "customer_id",
            "merchant_id",
            "event_timestamp",
            "amount",
            "currency",
            "status",
        ],
    )

    cleaned = clean_and_deduplicate(transactions)
    aggregate = aggregate_daily_transactions(cleaned).first()

    assert cleaned.count() == 1
    assert aggregate["event_date"].isoformat() == "2024-12-31"
