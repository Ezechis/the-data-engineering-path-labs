"""Make April 2027, as the rented warehouse has written it down: one line for each question that somebody asked.

    python make_april.py        writes in/april.csv

The firm and its questions are invented, and they come out the same every time.
"""

import csv
import random
from collections.abc import Iterator
from datetime import datetime, timedelta
from pathlib import Path

FIRST, LAST = datetime(2027, 4, 1), datetime(2027, 5, 1)
ALL = 12.0                                                            # so many gigabytes has the large table: every order since 2024
WALL_BEGINS, WALL_IS_MENDED = datetime(2027, 4, 21, 14), datetime(2027, 4, 26, 10)
EVENING = [(20, 0.4), (35, 1.2), (30, 1.2), (240, ALL), (60, 2.0), (45, 1.6), (90, 2.4), (30, 0.8), (25, 0.8), (110, 2.2),
           (40, 0.6), (20, 0.4), (15, 0.3), (12, 0.1)]                # what the evening asks, one after another: seconds, gigabytes


def one_day(day: datetime, dice: random.Random) -> Iterator[tuple]:
    """Yield what is asked on a working day, without the page on the wall."""
    at = day + timedelta(hours=18)
    for seconds, gigabytes in EVENING:
        yield at, "evening", seconds, gigabytes
        at += timedelta(seconds=seconds + 2)
    for hour in range(8, 18):                                         # a page for each of the four branches, every hour
        for branch in range(4):
            yield day + timedelta(hours=hour, seconds=branch * 6), "reports", 5, 0.6
    for number in range(45):                                          # people, whenever they like
        at = day + timedelta(hours=8, seconds=int(dice.random() * 9 * 3600))
        yield (at, "people", 25, ALL) if number % 9 == 0 else (at, "people", 4 + int(dice.random() * 9), 0.3)


def emeka_makes_the_star_again() -> Iterator[tuple]:
    """Yield one busy hour, on Monday, 12 April. It was planned, and it was right."""
    for number in range(30):
        yield datetime(2027, 4, 12, 10) + timedelta(seconds=100 * number), "people", 90, ALL


def the_wall() -> Iterator[tuple]:
    """Yield what the page on the wall asks: at first every minute and for everything, and since that Monday only what is new."""
    at = WALL_BEGINS
    while at < LAST:
        mended = at >= WALL_IS_MENDED
        if not mended:
            yield at, "the wall", 12, ALL
        elif at.weekday() < 5 and 8 <= at.hour < 17:
            yield at, "the wall", 1, 0.02
        at += timedelta(minutes=15 if mended else 1)


def main() -> None:
    """Write the month."""
    dice, day, asked = random.Random("april 2027"), FIRST, [*the_wall(), *emeka_makes_the_star_again()]
    while day < LAST:
        if day.weekday() < 5:
            asked += one_day(day, dice)
        day += timedelta(days=1)
    Path("in").mkdir(exist_ok=True)
    with open("in/april.csv", "w", encoding="utf-8", newline="") as file:
        book = csv.writer(file, lineterminator="\n")
        book.writerow(["moment", "who", "seconds", "gigabytes"])
        book.writerows(sorted(asked))


if __name__ == "__main__":
    main()
