"""Make March 2027, as the landlord's meter has seen it: one line for each thing that cost something in an hour.

    python make_month.py        writes in/meter.csv

The firm, its machines and all prices are invented, and it comes out the same every time.
"""

import csv
from collections.abc import Iterator
from datetime import datetime, timedelta
from pathlib import Path

FIRST, NOW = datetime(2027, 3, 4), datetime(2027, 3, 30, 8)      # rented on a Thursday. The meter is read on Tuesday, 30 March, at eight
HOLIDAYS = {datetime(2027, 3, 26).date(), datetime(2027, 3, 29).date()}      # Good Friday and Easter Monday
HOME, OREGON = "af-south-1", "us-west-2"


def hour_by_hour() -> Iterator[tuple]:
    """Yield what each hour has cost."""
    hour = FIRST
    while hour < NOW:
        at_work = hour.weekday() < 5 and hour.date() not in HOLIDAYS
        if hour.hour == 0:
            yield hour, "the depot", HOME, 1, 0.9000, "depot", "landlord"
        if at_work and 9 <= hour.hour < 17:
            yield hour, "computer, small", HOME, 1, 0.2100, "reports", "reader"
        if at_work and hour.hour == 18:
            yield hour, "computer, middle", HOME, 1, 0.6200, "evening", "evening"
        if at_work and hour.hour == 20:
            yield hour, "sent out", HOME, 1, 0.5500, "branches", "copier"
        if hour >= datetime(2027, 3, 9, 14):                     # "only for a trial"
            yield hour, "computer, middle", HOME, 1, 0.6200, "", "everything"
        if hour >= datetime(2027, 3, 26, 12):                    # Good Friday, noon
            yield hour, "computer, very large", OREGON, 40, 40 * 4.1000, "", "everything"
        hour += timedelta(hours=1)


def main() -> None:
    """Write the meter's book."""
    Path("in").mkdir(exist_ok=True)
    with open("in/meter.csv", "w", encoding="utf-8", newline="") as file:
        book = csv.writer(file, lineterminator="\n")
        book.writerow(["hour", "what", "place", "how_many", "dollars", "bought_for", "card"])
        book.writerows((hour, what, place, many, f"{dollars:.4f}", tag, card) for hour, what, place, many, dollars, tag, card in hour_by_hour())


if __name__ == "__main__":
    main()
