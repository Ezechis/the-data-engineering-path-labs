"""Fetch one day from a list of rates, and save it in this book's own format.

    python3 cbn_day.py 2026-12-23

RATES_URL says where the list is. The whole answer is kept in raw/ as it came. The one
day goes into work/, as a CSV file that ratesparser can read.
"""

import argparse
import csv
import io
import json
import logging
import sys
from datetime import date
from pathlib import Path

import land
from fetcher import FetchError, SettingsError, fetch, read_settings, save

HEADINGS = ["rate_date", "currency", "buying", "central", "selling"]
THEIR_NAMES = ["ratedate", "currency", "buyingrate", "centralrate", "sellingrate"]


def rows_for(day: date, body: bytes) -> list[list[str]]:
    """Pick one day's rows out of the list, with the fields in this book's order."""
    try:
        rates = json.loads(body)
        wanted = [rate for rate in rates if rate["ratedate"] == day.isoformat()]
        return [[rate[name] for name in THEIR_NAMES] for rate in wanted]
    except (ValueError, KeyError, TypeError):
        raise FetchError(
            "the answer is not a list of rates. Has the publisher changed it?"
        ) from None


def covered(body: bytes) -> str:
    """Say from which day to which day the list goes. A day outside it may have rates all the same."""
    days = sorted(rate["ratedate"] for rate in json.loads(body))
    return f"The list goes from {days[0]} to {days[-1]}" if days else "The list is empty"


def as_csv(rows: list[list[str]]) -> bytes:
    """Write the headings and the rows as a CSV file, and return its bytes."""
    text = io.StringIO()
    writer = csv.writer(text, lineterminator="\n")
    writer.writerow(HEADINGS)
    writer.writerows(rows)
    return text.getvalue().encode("utf-8")


def main(words: list[str] | None = None) -> int:
    """Do the work, and return the exit code."""
    parser = argparse.ArgumentParser(prog="cbn_day")
    parser.add_argument("day", type=date.fromisoformat, help="the day to fetch, like 2026-12-23")
    day = parser.parse_args(words).day
    logging.basicConfig(format="%(levelname)s %(message)s")

    try:
        settings = read_settings()
        body = fetch(settings.url, settings)
        rows = rows_for(day, body)
    except (FetchError, SettingsError) as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return 1
    if not rows:
        print(f"NOT ON THE LIST: {day}. {covered(body)}", file=sys.stderr)
        return 3
    land.keep(body, "cbn_day", day, "list.json")
    save(as_csv(rows), Path(f"work/cbn_{day}.csv"))
    print(f"saved work/cbn_{day}.csv, {len(rows)} rates")
    return 0


if __name__ == "__main__":
    sys.exit(main())
