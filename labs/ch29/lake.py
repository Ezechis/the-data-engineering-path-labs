"""Bring the trades to the depot, and ask for March from afar.

    python3 lake.py bring     as 315 small files, and as three
    python3 lake.py march     what does one question cost, in visits?
"""

import shutil
import sys
from pathlib import Path

import duckdb
from visitor import Visitor

WANTED = ("traded_on", "symbol", "quantity", "price")
SEEN = Path("work/seen")


def bring() -> None:
    """Write the files here first, and then put them into the depot."""
    lake = Visitor("naija")
    trades = "read_csv('work/trades.csv', types = {'client_no': 'VARCHAR', 'price': 'DECIMAL(10, 2)', 'quantity': 'INTEGER'})"
    duckdb.sql(f"CREATE TABLE trades AS SELECT * EXCLUDE (remark), strftime(traded_on, '%Y-%m') AS month, strftime(traded_on, '%Y-%m-%d-') || hour(clock) AS hour FROM {trades}")
    for place, each in (("small", "hour"), ("large", "month")):
        for (name, month) in duckdb.sql(f"SELECT DISTINCT {each}, month FROM trades ORDER BY ALL").fetchall():
            here = Path("work/one.parquet")
            duckdb.sql(f"COPY (SELECT * EXCLUDE (month, hour) FROM trades WHERE {each} = '{name}' ORDER BY trade_no) TO '{here.as_posix()}' (PARQUET_VERSION v2, ROW_GROUP_SIZE 20480, COMPRESSION uncompressed)")
            lake.put(f"{place}/month={month}/{name}.parquet", here.read_bytes())
        print(f"{place}: {len(lake.names(place + '/'))} files")


def look_from_afar(lake: Visitor, name: str, here: Path) -> None:
    """Fetch only what the question needs, and put it into an otherwise empty file, each piece at its place.

    This is what DuckDB and others do: first the end of the file, then the list of contents, then the columns.
    """
    end = lake.get(name, "-8")
    contents = lake.get(name, f"-{int.from_bytes(end[:4], 'little') + 8}")
    size = lake.size[name]
    with open(here, "wb") as file:
        file.truncate(size)
        file.seek(size - len(contents))
        file.write(contents)
    pieces = duckdb.sql(f"""
        SELECT coalesce(dictionary_page_offset, data_page_offset), total_compressed_size
        FROM parquet_metadata('{here.as_posix()}') WHERE path_in_schema IN {WANTED} ORDER BY 1""").fetchall()
    with open(here, "r+b") as file:
        for start, length in pieces:
            file.seek(start)
            file.write(lake.get(name, f"{start}-{start + length - 1}"))


def march(place: str) -> tuple[Visitor, list]:
    """Make the month's report from the files under one place. The name says which month is in a file."""
    lake = Visitor("naija")
    shutil.rmtree(SEEN, ignore_errors=True)
    SEEN.mkdir()
    for name in lake.names(f"{place}/month=2026-03/"):
        look_from_afar(lake, name, SEEN / name.split("/")[-1])
    worth = duckdb.sql(f"SELECT symbol, sum(quantity * price) FROM '{SEEN}/*.parquet' GROUP BY symbol ORDER BY symbol").fetchall()
    return lake, worth


if __name__ == "__main__":
    if sys.argv[1:] == ["bring"]:
        bring()
    else:
        answers = []
        for place in ("small", "large"):
            lake, worth = march(place)
            answers.append(worth)
            print(f"{place}: {lake.visits:>4} visits, {lake.bytes:>9,} bytes")
        print("the same answer:", answers[0] == answers[1])
