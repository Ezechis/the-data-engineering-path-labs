"""How much of each share changed hands on each day? One line at a time, however many there are.

    python belt.py orders.csv
"""

import csv
import sys
from collections.abc import Iterable, Iterator
from dataclasses import dataclass
from decimal import Decimal

Totals = dict[tuple[str, str], tuple[int, int, Decimal]]


@dataclass(frozen=True, slots=True)
class Event:
    """One line of the list: an order was placed, changed or withdrawn, or there was a deal."""

    line_no: str
    day: str
    what: str
    symbol: str
    quantity: int
    price_ngn: Decimal
    country: str


def rows(path: str) -> Iterator[dict[str, str]]:
    """Take one line after another from the file."""
    with open(path, encoding="utf-8", newline="") as file:
        yield from csv.DictReader(file)


def checked(lines: Iterable[dict[str, str]], odd: list[str]) -> Iterator[Event]:
    """Let through what is a proper line. Write down the number of each one that is not."""
    for line in lines:
        try:
            event = Event(line["line_no"], line["moment"][:10], line["what"], line["symbol"],
                          int(line["quantity"]), Decimal(line["price_ngn"]), line["country"])
            if event.quantity <= 0:
                raise ValueError("not a quantity")
        except (ValueError, ArithmeticError):
            odd.append(line["line_no"])
            continue
        yield event


def only_deals(events: Iterable[Event]) -> Iterator[Event]:
    """Let through the deals. Nothing changes hands when an order is placed."""
    for event in events:
        if event.what == "deal":
            yield event


def add_up(deals: Iterable[Event]) -> Totals:
    """Count the deals, the shares and the naira of each day and share. Only this has to be remembered."""
    totals: Totals = {}
    for deal in deals:
        count, shares, naira = totals.get((deal.day, deal.symbol), (0, 0, Decimal(0)))
        totals[deal.day, deal.symbol] = count + 1, shares + deal.quantity, naira + deal.quantity * deal.price_ngn
    return totals


def show(totals: Totals, odd: list[str]) -> None:
    """Print a line for each day and share, and say what was put aside."""
    for (day, symbol), (count, shares, naira) in sorted(totals.items()):
        print(f"{day}  {symbol:<10}  {count:>6,} deals  {shares:>11,} shares  {naira:>16,.2f} naira")
    if odd:
        print(f"put aside: {len(odd)} lines, {', '.join(odd[:5])}")


def main() -> None:
    """Put the chain together, and let it run."""
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    path = sys.argv[1]
    odd: list[str] = []
    totals = add_up(only_deals(checked(rows(path), odd)))
    show(totals, odd)


if __name__ == "__main__":
    main()
