"""Make up a month of visits to the brokerage's client page, and write them to work/visits.csv.

Every number here is invented by a formula, and the same every time. The page is open from nine
to five on working days. On 31 March, between two and four, something else keeps the database busy.
"""

import csv
import random
from datetime import date, time, timedelta
from pathlib import Path

PAGES = ["balance", "holdings", "prices", "statement"]
OPENS, HOURS = 9, 8
BAD_DAY, BAD_HOURS = date(2026, 3, 31), (14, 15)


def how_long(chance: random.Random, day: date, clock: time) -> int:
    """Return how many milliseconds one visit takes."""
    if day == BAD_DAY and clock.hour in BAD_HOURS:
        return 2500 + int(9000 * chance.random())
    usual = 45 + int(130 * chance.random() ** 3)
    # About one visit in 90 asks for something that nobody has asked for lately.
    return usual + (250 + int(500 * chance.random()) if chance.random() < 1 / 90 else 0)


def visits() -> list[tuple]:
    """Return every visit of March 2026, in order."""
    chance, rows = random.Random(26), []
    for day in (date(2026, 3, 1) + timedelta(n) for n in range(31)):
        if day.weekday() >= 5:
            continue
        many = 1400 + chance.randrange(200) + (300 if day == BAD_DAY else 0)
        # At the end of the month most people look in the morning.
        clock = sorted(chance.random() ** (1.6 if day == BAD_DAY else 1) * HOURS * 3600 for _ in range(many))
        for seconds in map(int, clock):
            at = time(OPENS + seconds // 3600, seconds // 60 % 60, seconds % 60)
            rows.append((day, at, chance.choice(PAGES), how_long(chance, day, at)))
    return rows


def main() -> None:
    """Write the file."""
    rows = visits()
    Path("work").mkdir(exist_ok=True)
    with open("work/visits.csv", "w", encoding="utf-8", newline="") as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow(["visit", "day", "clock", "page", "ms"])
        writer.writerows((number, *row) for number, row in enumerate(rows, start=1))
    print(f"wrote work/visits.csv: {len(rows):,} visits")


if __name__ == "__main__":
    main()
