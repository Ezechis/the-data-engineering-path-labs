"""On which days is the exchange open? The list of holidays is data, and somebody writes a line into it now and then.

    python days.py 2024-04-08 2024-04-12        three ways to answer, for some days of a real April

holidays.csv has a second column that most people forget: the day on which the holiday was announced.
"""

import csv
import sys
from datetime import date, timedelta
from pathlib import Path

HERE = Path(__file__).resolve().parent
COPIED_ON = date(2024, 4, 2)                    # when the second program was written, with the holidays in it


def holidays(known_on: date | None = None) -> dict[date, str]:
    """Return the holidays, or those that had been announced by a certain day."""
    with open(HERE / "holidays.csv", encoding="utf-8", newline="") as file:
        lines = [line for line in csv.DictReader(file) if known_on is None or line["announced"] <= str(known_on)]
    return {date.fromisoformat(line["holiday"]): line["name"] for line in lines}


def is_open(day: date, known_on: date | None = None) -> bool:
    """Is it a day from Monday to Friday, and no holiday?"""
    return day.weekday() < 5 and day not in holidays(known_on)


def working_days(first: date, last: date) -> list[date]:
    """Return the days on which the exchange is open."""
    every = [first + timedelta(days=number) for number in range((last - first).days + 1)]
    return [day for day in every if is_open(day)]


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    day, last = date.fromisoformat(sys.argv[1]), date.fromisoformat(sys.argv[2])
    print("              Monday to Friday   list copied on 2 April   list read that evening")
    while day <= last:
        ways = (day.weekday() < 5, is_open(day, COPIED_ON), is_open(day, day))
        line = "".join(f"{'begins' if way else 'stays at home':<21}" for way in ways)
        print(f"{day:%a %d %B}  {line}{holidays().get(day, '')}".rstrip())
        day += timedelta(days=1)
