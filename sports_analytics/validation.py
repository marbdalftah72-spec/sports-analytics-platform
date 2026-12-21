"""Validation helpers raising ValidationError with clear messages."""
from __future__ import annotations
from datetime import date
from .exceptions import ValidationError

def require_non_empty_str(value, field: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValidationError(f"{field} must be a non-empty string")
    return value.strip()

def require_non_negative_int(value, field: str) -> int:
    if isinstance(value, bool) or not isinstance(value, int) or value < 0:
        raise ValidationError(f"{field} must be a non-negative integer")
    return value

def require_positive_number(value, field: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)) or value <= 0:
        raise ValidationError(f"{field} must be a positive number")
    return float(value)

def require_in_range(value, lo, hi, field: str):
    if not (lo <= value <= hi):
        raise ValidationError(f"{field} must be between {lo} and {hi}")
    return value

def require_choice(value, choices, field: str):
    if value not in choices:
        raise ValidationError(f"{field} must be one of {sorted(choices)}")
    return value

def require_iso_date(value, field: str = "date") -> str:
    try:
        return date.fromisoformat(str(value)).isoformat()
    except ValueError:
        raise ValidationError(f"{field} must be an ISO date (YYYY-MM-DD)") from None

def require_distinct(a, b, field: str = "teams"):
    if a == b:
        raise ValidationError(f"{field} must be distinct")
