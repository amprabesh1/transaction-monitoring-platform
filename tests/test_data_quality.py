from data_quality.validation import transaction_quality_issues


def test_quality_check_reports_invalid_required_fields() -> None:
    issues = transaction_quality_issues(
        {
            "transaction_id": "",
            "customer_id": "customer",
            "merchant_id": "merchant",
            "amount": "0",
            "currency": "usd",
            "event_timestamp": None,
            "status": "unknown",
        }
    )
    assert set(issues) == {
        "missing_transaction_id",
        "missing_event_timestamp",
        "invalid_amount",
        "invalid_currency",
        "invalid_status",
    }
