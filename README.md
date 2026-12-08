# Transaction Monitoring Data Platform

> **Actively under development.** This repository is a portfolio starter using synthetic
> data only. It is not a production payment system, and rule matches are review signals—not
> findings of fraud. Authentication, operational controls, and a complete Spark-to-PostgreSQL
> workflow are not implemented.

## Overview

This project demonstrates an incremental data engineering approach to payment-event ingestion,
data quality, batch processing, analytics, and transaction monitoring. It accepts validated
events through FastAPI, writes idempotent raw payloads to PostgreSQL, and includes PySpark
transformations for standardization, deduplication, merchant enrichment, and daily aggregation.
The sample stack is intended for local learning and extension, not for processing real payments.

## Business problem and objectives

Payment platforms need consistent transaction data to understand customer behavior, payment
trends, merchant activity, and events that merit investigation. The starter objectives are to:

- Validate incoming transaction events and retain their original payloads for replay.
- Standardize and aggregate synthetic records with explicit data-quality checks.
- Provide example SQL for operational and behavioral analysis.
- Demonstrate configurable review rules while separating alerts from fraud determinations.

## Technology stack

Python 3.12, FastAPI, Pydantic, PySpark/Apache Spark, PostgreSQL, SQL, Docker Compose, and
pytest. Git and GitHub are used for version control and collaboration.

## System architecture

```mermaid
flowchart LR
    S[Synthetic customers, merchants, payments, devices, locations, events] --> API[FastAPI + Pydantic]
    API -->|validated raw JSON| PG[(PostgreSQL: raw layer)]
    S --> SPARK[PySpark batch transformations]
    PG -. planned JDBC source .-> SPARK
    SPARK -->|standardize, deduplicate, enrich, aggregate| OUT[Local Parquet aggregates]
    OUT -. planned load .-> PG
    PG --> SQL[SQL analytics and review queries]
    RULES[Illustrative monitoring rules] --> REVIEW[Events requiring analyst review]
    SPARK --> RULES
```

The dotted PostgreSQL/Spark connections are planned. The API-to-raw-table path, local
sample-file Spark job, SQL schema, and standalone Python review-rule helper are implemented.

## End-to-end data pipeline workflow

1. Generate deterministic sample CSV files with `python -m data.generate_synthetic_data`.
2. Send a Pydantic-validated event to `POST /transactions`; the API rejects malformed records
   and stores valid JSON plus the original request text in the raw table. Conflicting
   transaction IDs are acknowledged without overwriting the first payload.
3. Run the PySpark batch job against the transaction sample CSV. It normalizes common fields,
   rejects malformed currency, status, amount precision, and timezone-less event timestamps,
   deduplicates by transaction ID, and writes daily aggregates to local Parquet using UTC dates.
4. Use `monitoring.rules.flag_transactions` to identify records for review, or adapt the example
   queries in `sql/analytics.sql`.
5. TODO: Add dimension loading, raw-table extraction, standardized PostgreSQL writes,
   aggregate persistence, and orchestration.

## Database schema and data model

`database/init/001_schema.sql` initializes synthetic dimensions (`customers`, `merchants`,
`payment_methods`, `devices`, and `locations`), raw JSON events, standardized transactions,
daily aggregates, and transaction review flags. Tables use UUID keys, foreign keys, `NUMERIC`
amounts, `TIMESTAMPTZ` event times, check constraints, and indexes for common customer, merchant,
status, and ingestion-time lookups. The API currently populates only `raw_transactions`.

See [docs/data_model.md](docs/data_model.md) for the table responsibilities. The standardized
model includes transaction, customer, merchant, optional payment method/device/location IDs,
amount, currency, event time, payment status, and an optional failure reason.

## Data quality strategy

- Validate required identifiers, positive decimal amounts, three-letter uppercase currencies,
  timezone-aware timestamps, and known payment statuses at the API boundary.
- Reject unknown API fields and bound amount precision and failure-reason length.
- Keep original accepted request text alongside queryable JSON in the raw table; do not silently
  rewrite source payloads.
- The Spark starter drops records without key IDs, timezone-aware timestamps, positive amounts
  with at most two decimal places, valid currency codes, or known statuses. It keeps one event
  per transaction ID, preferring the latest timestamp and using a deterministic payload
  tiebreaker for equal timestamps.
- The Python quality helper reports missing keys and invalid amount, currency, or status values.
- TODO: Persist rejected-row details and quality metrics, enforce referential integrity during
  dimension joins, and add schema-evolution handling.

## Transaction monitoring methodology

`monitoring/rules.py` provides configurable illustrative rules for large amounts, duplicate
transaction IDs, repeated failed payments, and high transaction frequency within a time window.
`RuleSettings` exposes example thresholds that should be tuned against documented business
requirements. Flags are signals for analyst review only; they do not establish suspicious
intent or fraud. Thresholds, time zones, currency conversion, and production alert workflows
are not implemented.

## Repository structure

```text
config/                 Environment-backed local settings
data/samples/           Small deterministic synthetic CSV datasets
data/generate_synthetic_data.py
data_quality/           Reusable quality checks
database/init/          PostgreSQL schema initialization
docs/                   Data model documentation
ingestion/              FastAPI routes, Pydantic schemas, PostgreSQL writer
monitoring/             Illustrative configurable review rules
processing/             PySpark transformations and local batch entrypoint
sql/                    Analytics examples
tests/                  API, rule, quality, and Spark transformation tests
Dockerfile
docker-compose.yml
requirements.txt
```

## Local setup

Requirements: Python 3.12, Java 17 or newer for PySpark, and Docker Compose for the container
stack.

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m data.generate_synthetic_data
pytest
```

To start the API and PostgreSQL locally with Docker Compose:

```bash
cp .env.example .env
# Replace the placeholder password with a local development value.
docker compose up --build api
```

The API is available at `http://localhost:8000`; interactive API documentation is at
`http://localhost:8000/docs`. Check the service with `GET /health`. Example transaction payloads
are in `data/samples/transactions.csv`; each API request should contain one transaction record.
PostgreSQL initializes its schema on first startup. The database is not published to the host by
default.

Run the local Spark batch job in Docker with:

```bash
docker compose --profile batch run --rm processor
```

It reads the sample transactions and writes Parquet under `data/processed/`, which is ignored by
Git. `TRANSACTIONS_PATH` and `AGGREGATES_PATH` can be overridden for other mounted files.

## Development roadmap

1. Load and upsert synthetic dimension tables.
2. Add a replayable raw-to-standardized Spark job with PostgreSQL JDBC writes.
3. Persist daily aggregates and rule review flags; add integration tests against PostgreSQL.
4. Add orchestration, structured logging, metrics, and operational error handling.
5. Define documented threshold calibration, authentication, retention, privacy, and deployment
   controls before considering any non-synthetic data.

## Current implementation status

| Component | Status |
| --- | --- |
| Validated transaction and health endpoints | Implemented; transaction API writes raw JSON to PostgreSQL |
| PostgreSQL starter schema and SQL analytics examples | Implemented |
| Sample generator and synthetic source datasets | Implemented |
| PySpark cleansing, deduplication, merchant join, and daily aggregate | Implemented for local CSV input/output |
| Python quality checks and review rules | Implemented as illustrative helpers |
| Docker Compose API, database, and batch processor | Implemented for local development |
| Spark/PostgreSQL end-to-end integration, authentication, orchestration, production monitoring | Planned |
