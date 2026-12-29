"""Put the deals into a database, in one of four ways.

    python fill.py each 2000         one row after another, and each is a delivery of its own
    python fill.py together 2000     one row after another, and all of them are one delivery
    python fill.py loads 2000        five hundred rows at a time
    python fill.py file              the database fetches the file itself

The number says how many rows to take. Without it, all of them go in. With --time, it says how long that took.
"""

import csv
import sys
import time
from collections.abc import Iterable, Iterator
from itertools import islice

import duckdb

TABLE = "CREATE OR REPLACE TABLE deals (day DATE, symbol VARCHAR, quantity BIGINT, price_ngn DECIMAL(18,2), country VARCHAR)"
ONE_ROW = "INSERT INTO deals VALUES ($1, $2, $3, $4, $5)"
MANY_ROWS = "INSERT INTO deals SELECT unnest($1), unnest($2), unnest($3), unnest($4), unnest($5)"
THE_FILE = "COPY deals FROM 'deals.csv' (HEADER)"


def lines(most: int | None) -> Iterator[list[str]]:
    """Take one line after another from the file of the deals."""
    with open("deals.csv", encoding="utf-8", newline="") as file:
        reader = csv.reader(file)
        next(reader)
        yield from islice(reader, most)


def loads(rows: Iterable[list[str]], size: int) -> Iterator[list[list[str]]]:
    """Put the rows on lorries, so many on each. The last one may be half empty."""
    waiting = iter(rows)
    while load := list(islice(waiting, size)):
        yield load


def fill(database: duckdb.DuckDBPyConnection, way: str, most: int | None) -> int:
    """Put the rows in, and return how many times we went to the database."""
    if way == "file":
        database.execute(THE_FILE)
        return 1
    trips = 0
    if way != "each":
        database.execute("BEGIN")
    if way == "loads":
        for load in loads(lines(most), 500):
            database.execute(MANY_ROWS, [list(column) for column in zip(*load, strict=True)])
            trips += 1
    else:
        for line in lines(most):
            database.execute(ONE_ROW, line)
            trips += 1
    if way != "each":
        database.execute("COMMIT")
    return trips


def main(words: list[str]) -> None:
    """Fill the table, and say what it took."""
    way, *rest = [word for word in words if word != "--time"]
    with duckdb.connect("market.duckdb") as database:
        database.execute(TABLE)
        begun = time.perf_counter()
        trips = fill(database, way, int(rest[0]) if rest else None)
        seconds = time.perf_counter() - begun
        [(rows, shares)] = database.execute("SELECT count(*), sum(quantity) FROM deals").fetchall()
    print(f"{way}: {rows:,} rows with {shares:,} shares, in {trips:,} trip{'' if trips == 1 else 's'}")
    if "--time" in words:
        print(f"{seconds:.2f} seconds, or {seconds / rows * 1000:.3f} thousandths of a second for each row")


if __name__ == "__main__":
    if len(sys.argv) < 2 or sys.argv[1] not in ("each", "together", "loads", "file"):
        sys.exit(__doc__)
    main(sys.argv[1:])
