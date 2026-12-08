from datetime import datetime
from decimal import Decimal
from enum import StrEnum
from typing import Annotated
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, field_validator


class PaymentStatus(StrEnum):
    succeeded = "succeeded"
    failed = "failed"
    pending = "pending"


class TransactionIn(BaseModel):
    model_config = ConfigDict(extra="forbid")

    transaction_id: UUID
    customer_id: UUID
    merchant_id: UUID
    payment_method_id: UUID | None = None
    device_id: UUID | None = None
    location_id: UUID | None = None
    amount: Annotated[Decimal, Field(gt=0, max_digits=18, decimal_places=2)]
    currency: Annotated[str, Field(pattern=r"^[A-Z]{3}$")]
    event_timestamp: datetime
    status: PaymentStatus
    failure_reason: Annotated[str | None, Field(max_length=250)] = None

    @field_validator("event_timestamp")
    @classmethod
    def timestamp_must_include_timezone(cls, value: datetime) -> datetime:
        if value.tzinfo is None or value.utcoffset() is None:
            raise ValueError("event_timestamp must include a timezone")
        return value
