from decimal import Decimal, InvalidOperation
from typing import Any


def transaction_quality_issues(record: dict[str, Any]) -> list[str]:
    """Return basic quality issues without changing or dropping the source record."""
    issues = []
    for field in ("transaction_id", "customer_id", "merchant_id", "event_timestamp"):
        if record.get(field) in (None, ""):
            issues.append(f"missing_{field}")

    try:
        amount = Decimal(str(record.get("amount")))
        if not amount.is_finite() or amount <= 0:
            issues.append("invalid_amount")
    except (InvalidOperation, TypeError, ValueError):
        issues.append("invalid_amount")

    currency = record.get("currency")
    if (
        not isinstance(currency, str)
        or len(currency) != 3
        or not currency.isascii()
        or not currency.isalpha()
        or not currency.isupper()
    ):
        issues.append("invalid_currency")

    if record.get("status") not in {"succeeded", "failed", "pending"}:
        issues.append("invalid_status")
    return issues
