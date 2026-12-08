CREATE TABLE IF NOT EXISTS customers (
    customer_id UUID PRIMARY KEY,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS merchants (
    merchant_id UUID PRIMARY KEY,
    merchant_name TEXT NOT NULL,
    merchant_category TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS payment_methods (
    payment_method_id UUID PRIMARY KEY,
    method_type TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS devices (
    device_id UUID PRIMARY KEY,
    device_type TEXT
);

CREATE TABLE IF NOT EXISTS locations (
    location_id UUID PRIMARY KEY,
    country_code CHAR(2),
    region TEXT
);

CREATE TABLE IF NOT EXISTS raw_transactions (
    transaction_id UUID PRIMARY KEY,
    payload JSONB NOT NULL,
    payload_text TEXT NOT NULL,
    ingested_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS standardized_transactions (
    transaction_id UUID PRIMARY KEY,
    customer_id UUID NOT NULL REFERENCES customers(customer_id),
    merchant_id UUID NOT NULL REFERENCES merchants(merchant_id),
    payment_method_id UUID REFERENCES payment_methods(payment_method_id),
    device_id UUID REFERENCES devices(device_id),
    location_id UUID REFERENCES locations(location_id),
    amount NUMERIC(18, 2) NOT NULL CHECK (amount > 0),
    currency CHAR(3) NOT NULL,
    event_timestamp TIMESTAMPTZ NOT NULL,
    status TEXT NOT NULL CHECK (status IN ('succeeded', 'failed', 'pending')),
    failure_reason TEXT,
    processed_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS daily_transaction_aggregates (
    event_date DATE NOT NULL,
    currency CHAR(3) NOT NULL,
    status TEXT NOT NULL,
    transaction_count BIGINT NOT NULL,
    total_amount NUMERIC(20, 2) NOT NULL,
    PRIMARY KEY (event_date, currency, status)
);

CREATE TABLE IF NOT EXISTS transaction_review_flags (
    transaction_id UUID NOT NULL REFERENCES standardized_transactions(transaction_id),
    rule_name TEXT NOT NULL,
    flagged_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    PRIMARY KEY (transaction_id, rule_name)
);

CREATE INDEX IF NOT EXISTS idx_raw_transactions_ingested_at
    ON raw_transactions (ingested_at);
CREATE INDEX IF NOT EXISTS idx_standardized_customer_time
    ON standardized_transactions (customer_id, event_timestamp DESC);
CREATE INDEX IF NOT EXISTS idx_standardized_merchant_time
    ON standardized_transactions (merchant_id, event_timestamp DESC);
CREATE INDEX IF NOT EXISTS idx_standardized_status_time
    ON standardized_transactions (status, event_timestamp DESC);
