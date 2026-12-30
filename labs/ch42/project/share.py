"""Write the tables that other people may have, as Parquet, into share/.

    python src/share.py           write them again
    python src/share.py measure   compare ways to lay the exchange rates down

Nothing about a client is in here, and nothing about a single trade. What is shared, and how it is laid down, is explained in docs/layout.md.
contracts/for_others.json has what others rely on. If one of those columns were missing, nothing is written.
"""

import json
import re
import sys
import tempfile
from pathlib import Path

import duckdb
import safely

DATABASE = "work/markets.duckdb"
SHARED = Path("share")
PROMISED = Path(__file__).resolve().parents[1] / "contracts" / "for_others.json"
# The file: what is in it, and in which order.
TABLES = {
    "rates": ("SELECT rate_date, currency, central FROM rate_once", "currency, rate_date"),
    "prices": ("SELECT day, symbol, close, volume FROM prices", "symbol, day"),
    "inflation": ("SELECT month, basket, compared_with, percent FROM inflation", "basket, compared_with, month"),
    "branch_months": ("SELECT month, branch, count(*) AS trades, sum(naira) AS naira, sum(commission_ngn) AS commission_ngn"
                      " FROM wide_trades GROUP BY month, branch", "branch, month"),
}
# The way: folders for what, in which order, and how many rows are in a block.
CHOSEN = 8_192
WAYS = {
    "one file, by day": (None, "rate_date, currency", 122_880),
    "one file, by currency": (None, "currency, rate_date", 122_880),
    "the same, small blocks": (None, "currency, rate_date", CHOSEN),
    "a folder for each year": ("folder", "currency, rate_date", 122_880),
}
QUESTIONS = {
    "the dollar since 2001": "currency = 'US DOLLAR'",
    "all rates of one day": "rate_date = DATE '2026-01-15'",
}


def broken_promises(connection: duckdb.DuckDBPyConnection) -> list[str]:
    """Return every column that somebody relies on, and that would not be there any more."""
    promised = json.loads(PROMISED.read_text(encoding="utf-8"))["files"]
    here = {name: [row[0] for row in connection.execute(f"DESCRIBE {question}").fetchall()] for name, (question, _) in TABLES.items()}
    return [f"{name}.parquet would have no column {column}" for name, columns in promised.items()
            for column in columns if column not in here.get(name, [])]


def share(database: str = DATABASE, folder: Path = SHARED) -> None:
    """Write each table beside the old file first, so that a reader never finds half of one."""
    with duckdb.connect(database, read_only=True) as connection, tempfile.TemporaryDirectory() as aside:
        if broken := broken_promises(connection):
            raise SystemExit(f"REFUSED: {', and '.join(broken)}. contracts/for_others.json says who relies on it")
        folder.mkdir(exist_ok=True)
        for name, (question, order) in TABLES.items():
            made = Path(aside, name + ".parquet")
            connection.execute(f"COPY ({question} ORDER BY {order}) TO '{made.as_posix()}' (PARQUET_VERSION v2, ROW_GROUP_SIZE {CHOSEN})")
            safely.write(folder / made.name, made.read_bytes())
            [(rows,)] = connection.execute(f"SELECT count(*) FROM '{made.as_posix()}'").fetchall()
            print(f"{name + '.parquet':<22}{rows:>7,} rows{made.stat().st_size:>10,} bytes")


def lay_down(connection: duckdb.DuckDBPyConnection, way: str, place: Path) -> list[int]:
    """Write the rates in one of the ways, and return the sizes of the files."""
    folders, order, block = WAYS[way]
    options = f"FORMAT parquet, PARQUET_VERSION v2, ROW_GROUP_SIZE {block}"
    question = TABLES["rates"][0]
    if folders:
        question = f"SELECT *, year(rate_date) AS folder FROM ({question})"
        connection.execute(f"COPY ({question}) TO '{place.as_posix()}' ({options}, PARTITION_BY (folder), ORDER_BY ({order}))")
    else:
        place.mkdir()
        connection.execute(f"COPY ({question} ORDER BY {order}) TO '{place.as_posix()}/rates.parquet' ({options})")
    return [file.stat().st_size for file in place.rglob("*.parquet")]


def reads(connection: duckdb.DuckDBPyConnection, place: Path, asked: str) -> tuple[str, str]:
    """Return how many files DuckDB opened for a question, and how much it read."""
    plan = connection.execute(f"EXPLAIN ANALYZE SELECT rate_date, currency, central FROM '{place.as_posix()}/**/*.parquet' WHERE {asked}")
    words = plan.fetchall()[0][1]
    return re.search(r"Total Files Read: (\d+)", words)[1], re.search(r"Data Read: +(.+?) +│", words)[1]


def measure(database: str = DATABASE) -> None:
    """Print the table that docs/layout.md needs."""
    print(f"{'':<24}{'files':>5}{'bytes':>10}" + "".join(f"{asked:>25}" for asked in QUESTIONS))
    with duckdb.connect(database, read_only=True) as connection, tempfile.TemporaryDirectory() as aside:
        for number, way in enumerate(WAYS):
            place = Path(aside, str(number))
            sizes = lay_down(connection, way, place)
            found = [reads(connection, place, asked) for asked in QUESTIONS.values()]
            print(f"{way:<24}{len(sizes):>5}{sum(sizes):>10,}" + "".join(f"{files + (' file, ' if files == '1' else ' files, ') + read:>25}" for files, read in found))


if __name__ == "__main__":
    measure() if sys.argv[1:] == ["measure"] else share()
