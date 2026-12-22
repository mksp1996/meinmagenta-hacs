"""Read-only, provider-independent account data model."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime, timezone
from math import isfinite
import re
from typing import Any


class DataError(ValueError):
    """The source didn't return a supported, valid snapshot."""


@dataclass(frozen=True)
class Contract:
    id: str
    label: str
    kind: str | None = None
    tariff: str | None = None
    monthly_price_eur: float | None = None
    contract_end: date | None = None
    cancellation_deadline: date | None = None
    invoice_amount_eur: float | None = None
    invoice_date: date | None = None
    invoice_status: str | None = None
    outstanding_eur: float | None = None
    total_gb: float | None = None
    remaining_gb: float | None = None
    remaining_seconds: int | None = None
    available_gifts: int | None = None
    available_gift_gb: float | None = None

    @property
    def used_gb(self) -> float | None:
        if self.total_gb is None or self.remaining_gb is None:
            return None
        return round(max(0.0, self.total_gb - self.remaining_gb), 3)

    @property
    def remaining_percent(self) -> float | None:
        if self.total_gb is None or self.total_gb <= 0 or self.remaining_gb is None:
            return None
        return round(min(100.0, 100 * self.remaining_gb / self.total_gb), 2)


@dataclass(frozen=True)
class Account:
    contracts: tuple[Contract, ...]
    fetched_at: datetime
    source_updated_at: datetime | None = None


def _text(data: dict, key: str, *, required: bool = False) -> str | None:
    value = data.get(key)
    if value is None and not required:
        return None
    if not isinstance(value, str) or not value.strip() or len(value) > 200:
        raise DataError(f"Invalid text field: {key}")
    return value.strip()


def _number(data: dict, key: str, *, nonnegative: bool = True) -> float | None:
    value = data.get(key)
    if value is None:
        return None
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise DataError(f"Invalid number: {key}")
    try:
        number = float(value)
    except OverflowError as err:
        raise DataError(f"Invalid number: {key}") from err
    if not isfinite(number) or (nonnegative and number < 0):
        raise DataError(f"Invalid number: {key}")
    return number


def _integer(data: dict, key: str) -> int | None:
    number = _number(data, key)
    if number is None:
        return None
    if not number.is_integer():
        raise DataError(f"Invalid integer: {key}")
    return int(number)


def _date(data: dict, key: str) -> date | None:
    value = _text(data, key)
    if value is None:
        return None
    try:
        return date.fromisoformat(value)
    except ValueError as err:
        raise DataError(f"Invalid ISO date: {key}") from err


def parse_snapshot(payload: Any) -> Account:
    """Parse documented bridge schema version 1; never infer missing values."""
    if not isinstance(payload, dict) or type(payload.get("schema_version")) is not int or payload["schema_version"] != 1:
        raise DataError("Expected account snapshot schema_version 1")
    rows = payload.get("contracts")
    if not isinstance(rows, list) or not 1 <= len(rows) <= 100:
        raise DataError("Expected 1–100 contracts")
    ids: set[str] = set()
    contracts = []
    for row in rows:
        if not isinstance(row, dict):
            raise DataError("Expected contract object")
        contract_id = _text(row, "id", required=True)
        if not re.fullmatch(r"[a-zA-Z0-9_-]{1,48}", contract_id or "") or contract_id in ids:
            raise DataError("Invalid or duplicate contract ID")
        ids.add(contract_id)
        label = _text(row, "label", required=True)
        total = _number(row, "total_gb")
        remaining = _number(row, "remaining_gb")
        if total is not None and remaining is not None and remaining > total:
            raise DataError("Remaining volume exceeds total")
        contracts.append(Contract(
            id=contract_id, label=label,
            kind=_text(row, "kind"), tariff=_text(row, "tariff"),
            monthly_price_eur=_number(row, "monthly_price_eur"),
            contract_end=_date(row, "contract_end"),
            cancellation_deadline=_date(row, "cancellation_deadline"),
            invoice_amount_eur=_number(row, "invoice_amount_eur", nonnegative=False),
            invoice_date=_date(row, "invoice_date"),
            invoice_status=_text(row, "invoice_status"),
            outstanding_eur=_number(row, "outstanding_eur", nonnegative=False),
            total_gb=total, remaining_gb=remaining,
            remaining_seconds=_integer(row, "remaining_seconds"),
            available_gifts=_integer(row, "available_gifts"),
            available_gift_gb=_number(row, "available_gift_gb"),
        ))
    stamp = _text(payload, "source_updated_at")
    updated = None
    if stamp:
        try:
            updated = datetime.fromisoformat(stamp.replace("Z", "+00:00"))
            if updated.tzinfo is None or updated.utcoffset() is None:
                raise ValueError
        except ValueError as err:
            raise DataError("source_updated_at must include a timezone") from err
    return Account(tuple(contracts), datetime.now(timezone.utc), updated)
