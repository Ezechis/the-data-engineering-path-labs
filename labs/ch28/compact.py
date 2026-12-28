"""Many small files, and one large one for each month in their place.

    python3 compact.py arrive     write the trades as they come: a file for each hour of each day
    python3 compact.py            put the files of each month together
"""

import os
import sys
from pathlib import Path

import duckdb

FOLDER = Path("work/arriving")
# As in layouts.py, the last squeeze is left out, so that the sizes are the same on every computer.
BLOCK = "FORMAT parquet, ROW_GROUP_SIZE 20480, PARQUET_VERSION v2, COMPRESSION uncompressed"


def arrive() -> None:
    """Write one file for each hour, as a program would that delivers every hour."""
    FOLDER.mkdir(parents=True, exist_ok=True)
    database = duckdb.connect()
    database.sql("CREATE TABLE trades AS SELECT *, strftime(traded_on, '%Y-%m-%d-') || hour(clock) AS name FROM 'work/lean.parquet'")
    for (name,) in database.sql("SELECT DISTINCT name FROM trades ORDER BY name").fetchall():
        database.sql(f"COPY (SELECT * EXCLUDE (name) FROM trades WHERE name = '{name}' ORDER BY trade_no) TO '{FOLDER}/{name}.parquet' ({BLOCK})")


def look(when: str) -> None:
    """Do what a report does: read everything that lies in the folder."""
    [(files, size)] = duckdb.sql(f"SELECT count(*), sum(file_size_bytes) FROM parquet_file_metadata('{FOLDER}/*.parquet')").fetchall()
    [(rows, january)] = duckdb.sql(f"SELECT count(*), count(*) FILTER (month(traded_on) = 1) FROM '{FOLDER}/*.parquet'").fetchall()
    print(f"{when:<22}{files:>4} files, {size:>9,} bytes, {rows:>7,} trades, {january:>7,} of them in January")


def compact(month: str, watch=lambda when: None) -> None:
    """Write one file with all the trades of a month, in order, and take the small ones away."""
    small = sorted(FOLDER.glob(f"{month}-*.parquet"))
    new = FOLDER / f"{month}.part"
    names = [file.as_posix() for file in small]
    duckdb.sql(f"COPY (FROM read_parquet({names}) ORDER BY client_no, trade_no) TO '{new.as_posix()}' ({BLOCK})")
    before, after = (duckdb.sql(f"SELECT count(*), sum(quantity), sum(trade_no) FROM read_parquet({files})").fetchall()
                     for files in (names, [new.as_posix()]))
    if before != after:
        raise ValueError(f"{month}: {before} went in, and {after} came out")
    os.replace(new, FOLDER / f"{month}.parquet")
    watch("in between")
    for file in small:
        file.unlink()


if __name__ == "__main__":
    if sys.argv[1:] == ["arrive"]:
        arrive()
        look("as they came")
    else:
        compact("2026-01", watch=look)
        look("January is done")
        compact("2026-02")
        compact("2026-03")
        look("all three are done")
