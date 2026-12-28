"""Say how long each report of the project takes. Run it from the project's folder:

    python src/how_long.py
"""

import time
from pathlib import Path

import duckdb

DATABASE = "work/markets.duckdb"


def seconds_for(database, question):
    """Ask one question, fetch the whole answer, and return the time it took and the number of rows."""
    start = time.perf_counter()
    rows = database.execute(question).fetchall()
    return time.perf_counter() - start, len(rows)


def measure(database, folder):
    """Return the name, the seconds and the rows of each report, with the slowest first."""
    reports = [(path.stem, *seconds_for(database, path.read_text(encoding="utf-8")))
               for path in Path(folder).glob("*.sql")]
    return sorted(reports, key=lambda report: report[1], reverse=True)


def main():
    """Print one line for each report."""
    with duckdb.connect(DATABASE, read_only=True) as database:
        for name, seconds, rows in measure(database, "reports"):
            print(f"{seconds:7.3f} s  {rows:5} rows  {name}")


if __name__ == "__main__":
    main()
