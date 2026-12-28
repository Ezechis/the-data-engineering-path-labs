"""Measure what the project has promised, and say whether each promise is kept.

    python src/promises.py

The promises are in docs/what-we-ask.md, in words. Here they are as numbers. If you change one,
change both. One of them makes the whole database again, so this takes about half a minute.
"""

import shutil
import subprocess
import sys
import time
from datetime import date
from pathlib import Path
from typing import Callable, NamedTuple

import duckdb

import how_long
import land

DATABASE = "work/markets.duckdb"


class Promise(NamedTuple):
    """One promise: the words, the largest number that is still good, and how to measure it."""

    words: str
    limit: float
    unit: str
    measure: Callable[[], float]

    def line(self, measured: float) -> str:
        """Return the line for the table."""
        return f"{self.words:<48} {self.limit:>4g} {measured:>8.1f}  {self.unit:<8} {'kept' if measured <= self.limit else 'BROKEN'}"


def ask(sql: str):
    """Return the one value that a question answers with."""
    with duckdb.connect(DATABASE, read_only=True) as database:
        return database.execute(sql).fetchone()[0]


def making_it_again() -> float:
    """Make the database from what is in raw/, and return how many seconds that took."""
    started = time.perf_counter()
    # shutil.which, because Windows would look for a bash of its own first.
    subprocess.run([shutil.which("bash"), "make_db.sh"], check=True, capture_output=True)
    return time.perf_counter() - started


def slowest_report() -> float:
    """Return how long the slowest report takes. src/how_long.py has done that since Chapter 20."""
    with duckdb.connect(DATABASE, read_only=True) as database:
        return how_long.measure(database, "reports")[0][1]


def days_old(newest: date, today: date) -> int:
    """Return how old the newest rate is."""
    return (today - newest).days


def refused_in_100() -> float:
    """Return how many lines of the price lists could not be read, in 100."""
    refused = len(Path("work/refused.csv").read_text(encoding="utf-8").splitlines()) - 1
    return 100 * refused / (refused + ask("SELECT count(*) FROM prices"))


PROMISES = [
    Promise("Files that are not as they came", 0, "files", lambda: len(land.faults())),
    Promise("Making the database again", 120, "seconds", making_it_again),
    Promise("The slowest report", 1, "seconds", slowest_report),
    Promise("Age of the newest dollar rate", 5, "days",
            lambda: days_old(ask("SELECT max(rate_date) FROM published WHERE currency = 'US DOLLAR'"), date.today())),
    Promise("Lines of the price lists that nobody could read", 1, "in 100", refused_in_100),
]


def main() -> int:
    """Print the table. The exit code is 1 if a promise is broken."""
    print(f"{'promised':<47} {'most':>5} {'measured':>8}")
    broken = 0
    for promise in PROMISES:
        measured = promise.measure()
        print(promise.line(measured))
        broken += measured > promise.limit
    print(f"{len(PROMISES)} promises, {broken} broken")
    return 1 if broken else 0


if __name__ == "__main__":
    sys.exit(main())
