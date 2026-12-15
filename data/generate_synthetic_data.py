import csv
from pathlib import Path
from uuid import NAMESPACE_URL, uuid5


OUTPUT_DIR = Path(__file__).parent / "samples"


def synthetic_id(kind: str, value: str) -> str:
    return str(uuid5(NAMESPACE_URL, f"transaction-monitoring:{kind}:{value}"))


def write_csv(filename: str, rows: list[dict[str, str]]) -> None:
    with (OUTPUT_DIR / filename).open("w", newline="", encoding="utf-8") as output:
        writer = csv.DictWriter(output, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    customers = [
        {"customer_id": synthetic_id("customer", f"customer-{i}"), "segment": "synthetic"}
        for i in range(1, 4)
    ]
    merchants = [
        {
            "merchant_id": synthetic_id("merchant", f"merchant-{i}"),
            "merchant_name": f"Synthetic Merchant {i}",
            "merchant_category": category,
        }
        for i, category in enumerate(("retail", "travel"), start=1)
    ]
    payment_methods = [
        {
            "payment_method_id": synthetic_id("payment-method", method),
            "method_type": method,
        }
        for method in ("card", "wallet")
    ]
    devices = [
        {"device_id": synthetic_id("device", f"device-{i}"), "device_type": "synthetic"}
        for i in range(1, 3)
    ]
    locations = [
        {
            "location_id": synthetic_id("location", f"location-{i}"),
            "country_code": code,
            "region": "synthetic-region",
        }
        for i, code in enumerate(("US", "GB"), start=1)
    ]

    transaction_specs = [
        ("customer-1", "merchant-1", "2025-01-01T10:00:00Z", "25.00", "succeeded"),
        ("customer-1", "merchant-1", "2025-01-01T10:01:00Z", "30.00", "failed"),
        ("customer-1", "merchant-2", "2025-01-01T10:02:00Z", "30.00", "failed"),
        ("customer-1", "merchant-1", "2025-01-01T10:03:00Z", "30.00", "failed"),
        ("customer-2", "merchant-2", "2025-01-01T11:00:00Z", "12500.00", "succeeded"),
        ("customer-3", "merchant-1", "2025-01-01T12:00:00Z", "15.00", "succeeded"),
        ("customer-3", "merchant-2", "2025-01-01T12:01:00Z", "16.00", "succeeded"),
        ("customer-3", "merchant-1", "2025-01-01T12:02:00Z", "17.00", "succeeded"),
        ("customer-3", "merchant-2", "2025-01-01T12:03:00Z", "18.00", "succeeded"),
        ("customer-3", "merchant-1", "2025-01-01T12:04:00Z", "19.00", "succeeded"),
    ]
    transactions = []
    for index, (customer, merchant, timestamp, amount, payment_status) in enumerate(
        transaction_specs, start=1
    ):
        transactions.append(
            {
                "transaction_id": synthetic_id("transaction", f"transaction-{index}"),
                "customer_id": synthetic_id("customer", customer),
                "merchant_id": synthetic_id("merchant", merchant),
                "payment_method_id": synthetic_id(
                    "payment-method", "card" if index % 2 else "wallet"
                ),
                "device_id": synthetic_id("device", f"device-{(index % 2) + 1}"),
                "location_id": synthetic_id("location", f"location-{(index % 2) + 1}"),
                "event_timestamp": timestamp,
                "amount": amount,
                "currency": "USD",
                "status": payment_status,
                "failure_reason": "synthetic_decline" if payment_status == "failed" else "",
            }
        )
    transactions.append({**transactions[0]})

    for filename, rows in (
        ("customers.csv", customers),
        ("merchants.csv", merchants),
        ("payment_methods.csv", payment_methods),
        ("devices.csv", devices),
        ("locations.csv", locations),
        ("transactions.csv", transactions),
    ):
        write_csv(filename, rows)


if __name__ == "__main__":
    main()
