import os

from pyspark.sql import SparkSession

from processing.transforms import aggregate_daily_transactions, clean_and_deduplicate


def main() -> None:
    spark = SparkSession.builder.appName("transaction-monitoring-batch").getOrCreate()
    source_path = os.getenv("TRANSACTIONS_PATH", "data/samples/transactions.csv")
    output_path = os.getenv("AGGREGATES_PATH", "data/processed/daily_transactions")

    transactions = spark.read.option("header", True).option("inferSchema", True).csv(source_path)
    standardized = clean_and_deduplicate(transactions)
    aggregate_daily_transactions(standardized).write.mode("overwrite").parquet(output_path)
    spark.stop()


if __name__ == "__main__":
    main()
