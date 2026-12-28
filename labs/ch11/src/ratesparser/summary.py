"""Work out averages from rows that have been checked."""

from decimal import ROUND_HALF_EVEN, Decimal

from ratesparser.model import RateRow, RatesError

# The project keeps rates to four decimal places, so averages have four too.
FOUR_PLACES = Decimal("0.0001")


def only_currency(rows: list[RateRow], currency: str) -> list[RateRow]:
    """Return the rows for one currency, however its name was typed.

    Raises:
        RatesError: If there are none.
    """
    wanted = currency.strip().upper()
    found = [row for row in rows if row.currency == wanted]
    if not found:
        names = ", ".join(sorted({row.currency for row in rows}))
        raise RatesError(f"there are no rates for {wanted} in this file. It has {names}")
    return found


def central_rates(rows: list[RateRow]) -> dict[str, list[Decimal]]:
    """Gather the central rates under each currency's name, in alphabetical order."""
    rates = {}
    for row in sorted(rows, key=lambda row: row.currency):
        if row.currency not in rates:
            rates[row.currency] = []
        rates[row.currency].append(row.central)
    return rates


def average(rates: list[Decimal]) -> Decimal:
    """Return the average, rounded once, here, to four decimal places."""
    return (sum(rates) / len(rates)).quantize(FOUR_PLACES, ROUND_HALF_EVEN)
