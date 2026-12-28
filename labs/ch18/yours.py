"""Look at the load that you have written. It is run once, run twice, and run with a list that is broken.

    python yours.py ~/naija-markets/mine/orders_again.sql

It should put the orders of 26 January that are in data/orders_26_jan_again.csv in the place of the old ones,
as one thing, and leave every other day alone. All of it happens in a copy. Your own database is not touched.
"""

import os
import shutil
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

import duckdb

LAB = Path(__file__).resolve().parent
LIST = Path("data/orders_26_jan_again.csv")
BROKEN = "O-516,2026-01-26 15:00:00,0020981,CHIBANK,BUY,-5,62.00,APP,\n"  # nobody can buy fewer than no shares
THE_DAY = "SELECT order_id, quantity, limit_ngn FROM orders WHERE CAST(placed_at AS DATE) = '2026-01-26' ORDER BY ALL"
OTHER_DAYS = "SELECT * FROM orders WHERE CAST(placed_at AS DATE) <> '2026-01-26' ORDER BY ALL"
WANTED = f"SELECT order_id, quantity, CAST(limit_ngn AS DECIMAL(10,2)) FROM '{LIST.as_posix()}' ORDER BY ALL"


def new_database() -> duckdb.DuckDBPyConnection:
    """Return the brokerage in memory, as it is before the load."""
    database = duckdb.connect()
    for name in ("tables.sql", "load.sql"):
        database.execute((LAB / name).read_text(encoding="utf-8"))
    return database


def load(database: duckdb.DuckDBPyConnection, statements: str) -> str:
    """Run the load, and close the window after it. Return what DuckDB complained about, or nothing."""
    try:
        database.execute(statements)
        problem = ""
    except duckdb.Error as error:
        problem = str(error).strip()
    try:
        database.execute("ROLLBACK")  # what was not committed is gone when a window closes
    except duckdb.TransactionException:
        pass  # nothing was open
    return problem


def fault(statements: str) -> str:
    """Return the first thing that is wrong with the load, or nothing. Runs in a folder with data/ in it."""
    database = new_database()
    before, others = (database.execute(question).fetchall() for question in (THE_DAY, OTHER_DAYS))
    wanted = database.execute(WANTED).fetchall()
    for time in ("the first time", "the second time"):
        if problem := load(database, statements):
            return f"{time}, DuckDB refuses it. {problem}"
        after = database.execute(THE_DAY).fetchall()
        if after == before:
            return f"{time}, nothing has changed. Is there a COMMIT?"
        if after != wanted:
            here, there = {line[0] for line in after}, {line[0] for line in wanted}
            detail = (f"{min(here - there)} is still there, and it is not in the new list" if here - there else
                      f"{min(there - here)} is missing" if there - here else "an order is there twice, or is the old one")
            return f"{time}, 26 January is not what the list says: {detail}"
        if database.execute(OTHER_DAYS).fetchall() != others:
            return f"{time}, the orders of another day have changed"
    LIST.write_text(LIST.read_text(encoding="utf-8") + BROKEN, encoding="utf-8")
    database = new_database()
    load(database, statements)
    after = database.execute(THE_DAY).fetchall()
    if after != before:
        return f"the list had a broken line, and 26 January is left with {len(after)} orders. It had {len(before)}. All or nothing"
    return ""


def main(file: str) -> int:
    """Say whether the load works. The exit code is 1 if it does not."""
    path = Path(file).expanduser().resolve()
    if not path.is_file():
        print(f"There is no file {file}")
        return 1
    here = Path.cwd()
    with TemporaryDirectory() as folder:
        shutil.copytree(LAB / "data", Path(folder, "data"))
        os.chdir(folder)
        try:
            found = fault(path.read_text(encoding="utf-8"))
        finally:
            os.chdir(here)
    print(f"{path.name}: NOT YET. {found.replace(chr(10), ' ')}" if found else
          f"{path.name} works. Twice is the same as once, and a broken list changes nothing")
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:]) if len(sys.argv) == 2 else __doc__)
