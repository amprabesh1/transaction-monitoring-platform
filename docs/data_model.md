# Data model

The schema initializer at `database/init/001_schema.sql` creates the starter tables.

| Table | Purpose |
| --- | --- |
| `customers`, `merchants`, `payment_methods`, `devices`, `locations` | Synthetic or later-approved dimension records used to enrich events. |
| `raw_transactions` | Immutable validated API payloads, keyed by source transaction ID for idempotent ingestion. |
| `standardized_transactions` | Cleansed and typed events with dimension references and processing time. |
| `daily_transaction_aggregates` | Count and amount totals by date, currency, and status. |
| `transaction_review_flags` | Rule names attached to events that require analyst review. |

Amounts use `NUMERIC` and event times use `TIMESTAMPTZ`. API ingestion currently writes only
to `raw_transactions`, retaining both queryable JSON and the original request text. Moving
dimension loading and standardized/aggregate writes into a repeatable Spark-to-PostgreSQL job is
planned. Raw data is retained for replay and auditability.
