"""What does a trade cost the client? data/rates.csv has the rates, each with the day from which it counts."""

import csv
from dataclasses import dataclass
from datetime import date
from decimal import Decimal
from functools import cache
from pathlib import Path

RATES = Path("data/rates.csv")
KOBO = Decimal("0.01")


@dataclass(frozen=True)
class Trade:
    """One trade, as far as it is needed here."""

    day: date
    client_no: str
    branch: str                                         # empty, if it was made in the app
    naira: Decimal


@cache
def rates() -> list[tuple[date, str, Decimal]]:
    """Read the rates, the oldest first: from which day, for whom, how much."""
    with open(RATES, encoding="utf-8", newline="") as file:
        return sorted((date.fromisoformat(line["from_day"]), line["whom"], Decimal(line["percent"])) for line in csv.DictReader(file))


def rate_on(day: date, *whom: str) -> Decimal:
    """Return the rate that counted on a day, for the first of these names that had one by then."""
    for name in whom:
        begun = [percent for first, who, percent in rates() if who == name and first <= day]
        if begun:
            return begun[-1]
    raise ValueError(f"nobody has agreed on a rate for {' or '.join(whom)} on {day}")


def commission(trade: Trade) -> Decimal:
    """Return the commission for one trade, in naira, by the rate of its own day."""
    percent = rate_on(trade.day, trade.client_no, "a branch" if trade.branch else "the app")
    return (trade.naira * percent / 100).quantize(KOBO)
