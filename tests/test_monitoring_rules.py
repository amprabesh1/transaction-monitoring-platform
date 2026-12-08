from datetime import datetime, timedelta, timezone

from monitoring.rules import RuleSettings, flag_transactions


def test_rules_flag_large_duplicates_and_repeated_failures_for_review() -> None:
    now = datetime(2025, 1, 1, tzinfo=timezone.utc)
    events = [
        {
            "transaction_id": f"txn-{index}",
            "customer_id": "customer-1",
            "amount": 20,
            "status": "failed",
            "event_timestamp": now + timedelta(minutes=index),
        }
        for index in range(3)
    ]
    events.extend(
        [
            {
                **events[0],
                "amount": 20_000,
                "event_timestamp": now + timedelta(minutes=4),
            },
            {
                "transaction_id": "txn-4",
                "customer_id": "customer-2",
                "amount": 5,
                "status": "succeeded",
                "event_timestamp": now,
            },
        ]
    )

    flags = flag_transactions(
        events,
        RuleSettings(
            large_amount=10_000,
            failed_payment_limit=3,
            transaction_frequency_limit=10,
        ),
    )
    by_id = {flag["transaction_id"]: flag["reasons"] for flag in flags}
    assert "repeated_failed_payments" in by_id["txn-2"]
    assert "duplicate_transaction_id" in by_id["txn-0"]
    assert "unusually_large_amount" in by_id["txn-0"]
    assert all(flag["review_required"] for flag in flags)


def test_frequency_rule_flags_transactions_in_the_configured_window() -> None:
    now = datetime(2025, 1, 1, tzinfo=timezone.utc)
    events = [
        {
            "transaction_id": f"txn-{index}",
            "customer_id": "customer-1",
            "amount": "5.00",
            "status": "succeeded",
            "event_timestamp": now + timedelta(minutes=index),
        }
        for index in range(5)
    ]

    flags = flag_transactions(
        events,
        RuleSettings(transaction_frequency_limit=5, window_minutes=10),
    )

    assert flags == [
        {
            "transaction_id": "txn-4",
            "review_required": True,
            "reasons": ["unusual_transaction_frequency"],
        }
    ]


def test_malformed_records_are_left_to_quality_checks() -> None:
    assert flag_transactions([{}, {"customer_id": "customer-1"}]) == []
