from pyspark.sql import DataFrame, Window
from pyspark.sql import functions as F


def clean_and_deduplicate(transactions: DataFrame) -> DataFrame:
    """Normalize common fields, reject unusable rows, and keep one event per ID."""
    cleaned = (
        transactions.withColumn("currency", F.upper(F.trim(F.col("currency"))))
        .withColumn("status", F.lower(F.trim(F.col("status"))))
        .withColumn("amount", F.col("amount").cast("decimal(18, 2)"))
        .withColumn("event_timestamp", F.col("event_timestamp").cast("timestamp"))
        .filter(
            F.col("transaction_id").isNotNull()
            & F.col("customer_id").isNotNull()
            & F.col("merchant_id").isNotNull()
            & F.col("event_timestamp").isNotNull()
            & F.col("amount").isNotNull()
            & (F.col("amount") > 0)
        )
    )
    window = Window.partitionBy("transaction_id").orderBy(F.col("event_timestamp").desc())
    return (
        cleaned.withColumn("_row_number", F.row_number().over(window))
        .filter(F.col("_row_number") == 1)
        .drop("_row_number")
    )


def enrich_with_merchants(transactions: DataFrame, merchants: DataFrame) -> DataFrame:
    """Attach available merchant attributes while retaining unmatched events."""
    return transactions.join(merchants, on="merchant_id", how="left")


def aggregate_daily_transactions(transactions: DataFrame) -> DataFrame:
    """Aggregate transaction count and amount by event date, currency, and status."""
    return (
        transactions.withColumn("event_date", F.to_date("event_timestamp"))
        .groupBy("event_date", "currency", "status")
        .agg(
            F.countDistinct("transaction_id").alias("transaction_count"),
            F.sum("amount").alias("total_amount"),
        )
    )
