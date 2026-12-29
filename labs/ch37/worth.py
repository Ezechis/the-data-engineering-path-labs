"""What are so many shares worth, at the price of the last deal in the sample?

    python worth.py CHIBANK 1000
"""

import csv
import sys
from collections.abc import Iterable
from decimal import Decimal

from belt import Event, checked, only_deals, rows


def last_price(deals: Iterable[Event], symbol: str) -> Decimal | None:
    """Return the price of the last deal in a share, or None if there was no deal."""
    price = None
    for deal in deals:
        if deal.symbol == symbol:
            price = deal.price_ngn
    return price


def write_down(line_no: str, odd: list[str] = []) -> list[str]:
    """Put a number on a list of odd lines. If there is no list yet, begin one."""
    odd.append(line_no)
    return odd


def main(symbol: str, shares: int) -> None:
    """Say what the shares are worth."""
    price = last_price(only_deals(checked(rows("sample.csv"), [])), symbol)
    print(f"{price * shares:,.2f} naira")


if __name__ == "__main__":
    main(sys.argv[1], int(sys.argv[2]))
