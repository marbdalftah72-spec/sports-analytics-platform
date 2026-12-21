"""Small shared helpers."""
from __future__ import annotations
import re
from datetime import date

def slugify(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", text.strip().lower()).strip("-")

def clamp(value: float, lo: float, hi: float) -> float:
    return max(lo, min(hi, value))

def parse_date(value) -> date:
    if isinstance(value, date):
        return value
    return date.fromisoformat(str(value))

def round_half_up(value: float, places: int = 2) -> float:
    factor = 10 ** places
    import math
    return math.floor(value * factor + 0.5) / factor

def chunked(seq, size: int):
    if size <= 0:
        raise ValueError("size must be positive")
    for i in range(0, len(seq), size):
        yield seq[i:i + size]
