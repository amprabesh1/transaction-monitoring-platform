from pyspark.sql import DataFrame, Window
from pyspark.sql import functions as F


def clean_and_deduplicate(transactions: DataFrame) -> DataFrame:
    """Validate and normalize CSV-like source rows, keeping a deterministic event per ID."""
    transactions.sparkSession.conf.set("spark.sql.session.timeZone", "UTC")
    cleaned = (
        transactions.withColumn("currency", F.upper(F.trim(F.col("currency"))))
        .withColumn("status", F.lower(F.trim(F.col("status"))))
        .withColumn("_amount_text", F.trim(F.col("amount").cast("string")))
        .withColumn("_timestamp_text", F.trim(F.col("event_timestamp").cast("string")))
    )
    for column in ("transaction_id", "customer_id", "merchant_id"):
        cleaned = cleaned.withColumn(column, F.trim(F.col(column).cast("string")))
    cleaned = (
        cleaned.withColumn(
            "amount",
            F.when(
                F.col("_amount_text").rlike(r"^\d{1,16}(\.\d{1,2})?$"),
                F.col("_amount_text").cast("decimal(18, 2)"),
            ),
        )
        .withColumn(
            "event_timestamp",
            F.when(
                F.col("_timestamp_text").rlike(r"(?i)(Z|[+-]\d{2}:\d{2})$"),
                F.col("_timestamp_text").cast("timestamp"),
            ),
        )
        .filter(
            F.col("transaction_id").isNotNull()
            & (F.length(F.col("transaction_id")) > 0)
            & F.col("customer_id").isNotNull()
            & (F.length(F.col("customer_id")) > 0)
            & F.col("merchant_id").isNotNull()
            & (F.length(F.col("merchant_id")) > 0)
            & F.col("event_timestamp").isNotNull()
            & F.col("amount").isNotNull()
            & (F.col("amount") > 0)
            & F.col("currency").rlike(r"^[A-Z]{3}$")
            & F.col("status").isin("succeeded", "failed", "pending")
        )
        .drop("_amount_text", "_timestamp_text")
    )
    payload_fields = [F.col(column) for column in cleaned.columns]
    window = Window.partitionBy("transaction_id").orderBy(
        F.col("event_timestamp").desc(),
        F.to_json(F.struct(*payload_fields)).asc(),
    )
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
