"""Read a file of exchange rates, and refuse what cannot be trusted."""

import csv
import logging
from datetime import date
from decimal import Decimal, InvalidOperation
from pathlib import Path

from ratesparser.model import RateRow, RatesError

HEADINGS = ["rate_date", "currency", "buying", "central", "selling"]

logger = logging.getLogger(__name__)


def to_rate(text: str, field: str, where: str) -> Decimal:
    """Turn one field into an exact number.

    Args:
        text: The field, as it was in the file.
        field: Its heading, for the message.
        where: The file and the line, for the message.

    Returns:
        The rate.

    Raises:
        RatesError: If the text is not a number above zero.
    """
    try:
        rate = Decimal(text.strip())
    except InvalidOperation:
        raise RatesError(f"{where}: {field} {text!r} is not a number") from None
    if not rate.is_finite() or rate <= 0:
        raise RatesError(f"{where}: {field} {text!r} is not a number above zero")
    return rate


def read_row(fields: list[str], where: str) -> RateRow:
    """Turn the fields of one line into a RateRow.

    Args:
        fields: The five fields, as text.
        where: The file and the line, for the messages.

    Returns:
        The row, with a real date and exact rates.

    Raises:
        RatesError: If a field is missing or wrong, or the rates do not fit together.
    """
    if len(fields) != len(HEADINGS):
        raise RatesError(f"{where}: expected {len(HEADINGS)} fields, found {len(fields)}")
    day, currency, buying, central, selling = fields
    try:
        rate_date = date.fromisoformat(day.strip())
    except ValueError:
        raise RatesError(f"{where}: date {day!r} is not like 2025-01-13") from None

    row = RateRow(
        rate_date=rate_date,
        currency=currency.strip().upper(),
        buying=to_rate(buying, "buying", where),
        central=to_rate(central, "central", where),
        selling=to_rate(selling, "selling", where),
    )
    if not row.buying <= row.central <= row.selling:
        raise RatesError(
            f"{where}: buying {row.buying}, central {row.central} and "
            f"selling {row.selling} are not in rising order"
        )
    return row


def read_rates(path: Path) -> list[RateRow]:
    """Read a whole file of rates, and stop at the first bad line.

    Args:
        path: The CSV file.

    Returns:
        Every row, in the order of the file.

    Raises:
        RatesError: If the headings or any row are wrong, or there are no rows.
        FileNotFoundError: If the file is not there.
    """
    rows = []
    seen = set()
    with path.open(encoding="utf-8-sig", newline="") as file:
        reader = csv.reader(file)
        headings = next(reader, [])
        if headings != HEADINGS:
            raise RatesError(f"{path.name} line 1: the headings are {headings}, expected {HEADINGS}")
        for fields in reader:
            row = read_row(fields, f"{path.name} line {reader.line_num}")
            if (row.rate_date, row.currency) in seen:
                raise RatesError(
                    f"{path.name} line {reader.line_num}: "
                    f"{row.currency} is there twice for {row.rate_date}"
                )
            seen.add((row.rate_date, row.currency))
            rows.append(row)
    if not rows:
        raise RatesError(f"{path.name}: there are headings and no rates")
    logger.info("read %d rows from %s", len(rows), path.name)
    return rows
