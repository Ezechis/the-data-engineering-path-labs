"""Put January's files together, while somebody makes the report.

    python3 january.py             the new file first, and then away with the old ones
    python3 january.py --other     the other way round
"""

import os
import shutil
import sys
from pathlib import Path

import duckdb

FOLDER = Path("work/trades")
TRADES = "read_csv('work/trades.csv', types = {'client_no': 'VARCHAR', 'price': 'DECIMAL(10, 2)', 'quantity': 'INTEGER'})"


def lay_down(folder: Path = FOLDER) -> None:
    """One file for each day of January, and one each for February and March."""
    shutil.rmtree(folder, ignore_errors=True)
    folder.mkdir(parents=True)
    duckdb.sql(f"CREATE OR REPLACE TABLE trades AS SELECT * EXCLUDE (remark) FROM {TRADES}")
    days = duckdb.sql("SELECT DISTINCT strftime(traded_on, '%Y-%m-%d') FROM trades WHERE month(traded_on) = 1").fetchall()
    for name in [*sorted(day for (day,) in days), "2026-02", "2026-03"]:
        duckdb.sql(f"COPY (FROM trades WHERE starts_with(traded_on::VARCHAR, '{name}') ORDER BY trade_no) TO '{folder.as_posix()}/{name}.parquet'")


def report(when: str) -> None:
    """What was each month worth? Read everything that lies in the folder."""
    months = duckdb.sql(f"SELECT month(traded_on), sum(quantity * price) / 1e9 FROM '{FOLDER}/*.parquet' GROUP BY ALL").fetchall()
    worth = dict(months)
    print(f"{when:<12}" + "".join(f"{worth.get(month, 0):>10.2f}" for month in (1, 2, 3)) + f"{len(list(FOLDER.glob('*.parquet'))):>8} files")


if __name__ == "__main__":
    lay_down()
    print(f"{'billions':<12}{'January':>10}{'February':>10}{'March':>10}")
    report("before")
    old = sorted(FOLDER.glob("2026-01-*.parquet"))
    new = FOLDER / "2026-01.part"
    duckdb.sql(f"COPY (FROM read_parquet({[file.as_posix() for file in old]}) ORDER BY trade_no) TO '{new.as_posix()}' (FORMAT parquet)")
    steps = [lambda: os.replace(new, new.with_suffix(".parquet")), lambda: [file.unlink() for file in old]]
    first, second = reversed(steps) if sys.argv[1:] == ["--other"] else steps
    first()
    report("in between")
    second()
    report("after")
