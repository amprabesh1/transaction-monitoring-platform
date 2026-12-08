from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from decimal import Decimal, InvalidOperation
from typing import Any


@dataclass(frozen=True)
class RuleSettings:
    large_amount: Decimal = Decimal("10000.00")
    failed_payment_limit: int = 3
    transaction_frequency_limit: int = 5
    window_minutes: int = 10


def _event_time(value: datetime | str) -> datetime:
    if isinstance(value, str):
        value = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if value.tzinfo is None:
        value = value.replace(tzinfo=timezone.utc)
    return value


def flag_transactions(
    records: list[dict[str, Any]], rules: RuleSettings = RuleSettings()
) -> list[dict[str, Any]]:
    """Return transactions requiring review; a flag is not a fraud determination."""
    eligible = []
    by_customer: dict[str, list[tuple[datetime, dict[str, Any]]]] = defaultdict(list)
    for record in records:
        if any(
            record.get(field) in (None, "")
            for field in ("transaction_id", "customer_id", "event_timestamp")
        ):
            continue
        try:
            event_time = _event_time(record["event_timestamp"])
        except (TypeError, ValueError, OverflowError):
            continue
        eligible.append(record)
        by_customer[str(record["customer_id"])].append((event_time, record))

    duplicate_ids = {
        transaction_id
        for transaction_id, count in Counter(
            record.get("transaction_id") for record in eligible
        ).items()
        if transaction_id is not None and count > 1
    }

    reasons_by_record: dict[int, list[str]] = defaultdict(list)
    window = timedelta(minutes=rules.window_minutes)
    for customer_records in by_customer.values():
        customer_records.sort(key=lambda item: item[0])
        left = 0
        failed_count = 0
        for right, (event_time, record) in enumerate(customer_records):
            if record.get("status") == "failed":
                failed_count += 1
            while event_time - customer_records[left][0] > window:
                if customer_records[left][1].get("status") == "failed":
                    failed_count -= 1
                left += 1
            if right - left + 1 >= rules.transaction_frequency_limit:
                reasons_by_record[id(record)].append("unusual_transaction_frequency")
            if failed_count >= rules.failed_payment_limit:
                reasons_by_record[id(record)].append("repeated_failed_payments")

    flagged = []
    for record in eligible:
        reasons = reasons_by_record[id(record)]
        if record.get("transaction_id") in duplicate_ids:
            reasons.append("duplicate_transaction_id")
        try:
            if Decimal(str(record.get("amount", 0))) >= Decimal(str(rules.large_amount)):
                reasons.append("unusually_large_amount")
        except (InvalidOperation, TypeError, ValueError):
            pass
        if reasons:
            flagged.append(
                {
                    "transaction_id": record.get("transaction_id"),
                    "review_required": True,
                    "reasons": sorted(set(reasons)),
                }
            )
    return flagged
