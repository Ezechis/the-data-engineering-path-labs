"""January's files are put together again. This time there is a stock book.

    python3 books.py              put them together, and look in between
    python3 books.py --then       what was in the table on the first page?
"""

import sys
from pathlib import Path

import duckdb
from january import lay_down
from stock_book import Table
from visitor import Visitor

DAYS, HERE = Path("work/days"), Path("work/fetched")


def january(table: Table, page: int | None = None) -> str:
    """Fetch the files that the book names, and add up January."""
    HERE.mkdir(exist_ok=True)
    names = [name for name in table.files(page) if "/2026-01" in name]
    for name in names:
        (HERE / name.split("/")[-1]).write_bytes(table.depot.get(name))
    here = [(HERE / name.split("/")[-1]).as_posix() for name in names]
    [(trades, worth)] = duckdb.sql(f"SELECT count(*), sum(quantity * price) / 1e9 FROM read_parquet({here})").fetchall()
    return f"{len(names):>3} {'file, ' if len(names) == 1 else 'files,'} {trades:,} trades, {worth:.2f} billion"


def say(when: str, table: Table) -> None:
    lying = [name for name in table.depot.names("trades/data/") if "/2026-01" in name]
    print(f"{when:<12} page {table.newest()} says: {january(table)}   (lying there: {len(lying)} files)")


if __name__ == "__main__":
    depot = Visitor("naija")
    table = Table(depot, "trades")
    if sys.argv[1:] == ["--then"]:
        for number in range(1, table.newest() + 1):
            print(f"page {number}, {table.page(number)['why'] + ':':<26}{january(table, number)}")
        sys.exit()
    lay_down(DAYS)
    files = sorted(DAYS.glob("*.parquet"))
    for file in files:
        depot.put(f"trades/data/{file.name}", file.read_bytes())
    table.change([f"trades/data/{file.name}" for file in files], [], "the trades as they came")
    say("before", table)

    # A new file is brought in. It is in the depot now, and in no book.
    small = [name for name in table.files() if "/2026-01-" in name]
    new = "trades/data/2026-01-together.parquet"
    duckdb.sql("COPY (FROM 'work/days/2026-01-*.parquet' ORDER BY trade_no) TO 'work/together.parquet'")
    depot.put(new, Path("work/together.parquet").read_bytes())
    say("in between", table)
    table.change([new], small, "January put together")
    say("after", table)
