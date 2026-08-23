from __future__ import annotations

from datetime import datetime

GOOGLE_SHEETS_EPOCH = datetime(1899, 12, 30)


def parse_created_at(value: str) -> datetime:
    parsed = datetime.fromisoformat(value)
    return parsed.replace(tzinfo=None)


def excel_created_at_value(value: str) -> datetime:
    return parse_created_at(value)


def google_sheets_created_at_value(value: str) -> float:
    delta = parse_created_at(value) - GOOGLE_SHEETS_EPOCH
    return delta.days + (delta.seconds / 86400) + (delta.microseconds / 86400000000)
