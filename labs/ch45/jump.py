"""Look at what each hour has cost, and say on which hours somebody should have been called.

    python jump.py in/march.csv
    python jump.py in/april_hours.csv --times 5

An hour rings if it cost more than some times the dearest hour of the seven days before it, and more than one dollar.
After that it is quiet for a day, for one call is enough.
"""

import argparse
import csv
from datetime import datetime, timedelta
from typing import NamedTuple

WEEK, QUIET, LEAST = timedelta(days=7), timedelta(days=1), 1.0        # below one dollar nobody gets out of bed


class Hour(NamedTuple):
    """One hour of the meter's book."""
    begins: datetime
    dollars: float


def read_hours(path: str) -> list[Hour]:
    """Return the hours of a file, the oldest first."""
    with open(path, encoding="utf-8", newline="") as file:
        return [Hour(datetime.fromisoformat(line["hour"]), float(line["dollars"])) for line in csv.DictReader(file)]


def rings(hours: list[Hour], times: float = 3) -> list[tuple[Hour, float]]:
    """Return each hour that rings, and the dearest hour of the week before it."""
    found: list[tuple[Hour, float]] = []
    for place, hour in enumerate(hours):
        week = [other.dollars for other in hours[:place] if hour.begins - other.begins <= WEEK]
        if len(week) < 24 or (found and hour.begins - found[-1][0].begins < QUIET):
            continue                                                  # nothing to compare with yet, or it has rung already
        if hour.dollars > max(LEAST, times * max(week)):
            found.append((hour, max(week)))
    return found


def main() -> None:
    """Print the hours that ring."""
    ask = argparse.ArgumentParser()
    ask.add_argument("file")
    ask.add_argument("--times", type=float, default=3)
    given = ask.parse_args()
    hours = read_hours(given.file)
    found = rings(hours, given.times)
    for hour, dearest in found:
        known = hour.begins + timedelta(hours=1)
        so_far = sum(other.dollars for other in hours if other.begins <= hour.begins)
        print(f"{known:%A, %d %B, %H:%M}  RING. One hour cost {hour.dollars:.2f} dollars. In the week before, the dearest was {dearest:.2f}")
        print(f"{'':<28}Spent since the beginning: {so_far:.2f} dollars")
    print(f"{len(hours)} hours looked at, {len(found)} call{'' if len(found) == 1 else 's'}")


if __name__ == "__main__":
    main()
