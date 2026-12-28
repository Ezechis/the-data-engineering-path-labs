"""What a row of exchange rates is, and what goes wrong with one."""

from dataclasses import dataclass
from datetime import date
from decimal import Decimal


@dataclass(frozen=True)
class RateRow:
    """What one currency cost on one day, in naira for one unit of it."""

    rate_date: date
    currency: str
    buying: Decimal
    central: Decimal
    selling: Decimal


class RatesError(ValueError):
    """The rates cannot be used. The message says where, and why."""
