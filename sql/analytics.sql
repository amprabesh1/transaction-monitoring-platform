-- Daily transaction volume
SELECT event_timestamp::date AS event_date, currency, count(*) AS transaction_count
FROM standardized_transactions
GROUP BY event_timestamp::date, currency
ORDER BY event_date, currency;

-- Total payment amounts by day and status
SELECT event_timestamp::date AS event_date, currency, status, sum(amount) AS total_amount
FROM standardized_transactions
GROUP BY event_timestamp::date, currency, status
ORDER BY event_date, currency, status;

-- Customer spending behavior (successful payments only)
SELECT customer_id, currency, count(*) AS payment_count, sum(amount) AS total_spend,
       avg(amount) AS average_payment
FROM standardized_transactions
WHERE status = 'succeeded'
GROUP BY customer_id, currency
ORDER BY total_spend DESC;

-- Merchant transaction activity
SELECT t.merchant_id, m.merchant_name, count(*) AS transaction_count,
       sum(t.amount) FILTER (WHERE t.status = 'succeeded') AS successful_amount
FROM standardized_transactions AS t
JOIN merchants AS m USING (merchant_id)
GROUP BY t.merchant_id, m.merchant_name
ORDER BY transaction_count DESC;

-- Failed payment rates
SELECT event_timestamp::date AS event_date, currency,
       count(*) FILTER (WHERE status = 'failed') AS failed_count,
       count(*) AS total_count,
       count(*) FILTER (WHERE status = 'failed')::decimal / NULLIF(count(*), 0) AS failed_rate
FROM standardized_transactions
GROUP BY event_timestamp::date, currency
ORDER BY event_date, currency;

-- Unusual patterns for analyst review; these are not confirmed fraud.
SELECT transaction_id, customer_id, merchant_id, amount, currency, event_timestamp
FROM standardized_transactions
WHERE amount >= 10000
   OR transaction_id IN (
       SELECT transaction_id
       FROM (
           SELECT transaction_id,
                  count(*) OVER (
                      PARTITION BY customer_id
                      ORDER BY event_timestamp
                      RANGE BETWEEN INTERVAL '10 minutes' PRECEDING AND CURRENT ROW
                  ) AS recent_count
           FROM standardized_transactions
       ) AS recent_activity
       WHERE recent_count >= 5
   )
ORDER BY event_timestamp DESC;
