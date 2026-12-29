"""What has each branch earned in a month?

    python src/month.py 2027-01
"""

import csv
import sys
from collections.abc import Iterable, Iterator
from datetime import date
from decimal import Decimal
from pathlib import Path

from commission import Trade, commission

TRADES = Path("data/trades.csv")


def read(path: Path) -> Iterator[Trade]:
    """Take one trade after another from the file."""
    with open(path, encoding="utf-8", newline="") as file:
        for line in csv.DictReader(file):
            naira = int(line["quantity"]) * Decimal(line["price_ngn"])
            yield Trade(date.fromisoformat(line["trade_date"]), line["client_no"], line["branch"], naira)


def by_branch(trades: Iterable[Trade], month: str) -> dict[str, Decimal]:
    """Add up the commission of one month, for each branch."""
    totals: dict[str, Decimal] = {}
    for trade in trades:
        if f"{trade.day:%Y-%m}" == month:
            where = trade.branch or "The app"
            totals[where] = totals.get(where, Decimal(0)) + commission(trade)
    return totals


def main(month: str) -> None:
    """Print the page for the head of trading."""
    totals = by_branch(read(TRADES), month)
    for branch, naira in sorted(totals.items(), key=lambda pair: -pair[1]):
        print(f"{branch:<10} {naira:>12,}")
    print(f"{'together':<10} {sum(totals.values()):>12,}")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
