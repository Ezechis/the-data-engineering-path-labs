"""Two people change a table at the same time: each has begun before the other was finished. They get a small table of their own for it."""

import os
import tempfile
from pathlib import Path

import duckdb
from lake import COLUMNS, TYPES, newest, open_lake

LISTS = Path("in/trades").resolve().as_posix()


def bring(day: str) -> str:
    """Return the command that brings one evening."""
    return f"INSERT INTO trades FROM read_csv('{LISTS}/{day}.csv', {TYPES})"


def try_both(ada: duckdb.DuckDBPyConnection, tunde: duckdb.DuckDBPyConnection, what: str, first: str, second: str) -> None:
    """Let both begin at the same version, and let Tunde finish first."""
    print(f"{what}\n  both begin at version {newest(ada)}")
    ada.execute("BEGIN")
    tunde.execute("BEGIN")
    ada.execute(first)
    tunde.execute(second)
    tunde.execute("COMMIT")
    print(f"  Tunde  version {newest(tunde)}")
    try:
        ada.execute("COMMIT")
        print(f"  Ada    version {newest(ada)}")
    except duckdb.Error as error:
        if "onflict" not in str(error):
            raise
        print("  Ada    REFUSED: somebody else has changed the same paper meanwhile")


def main() -> None:
    """Try it twice: once with two lists, and once with one trade."""
    home = Path.cwd()
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder:
        os.chdir(folder)
        ada = open_lake()
        ada.execute(f"CREATE TABLE trades ({COLUMNS})")
        ada.execute(bring("2027-01-04"))
        tunde = ada.cursor()
        tunde.execute("USE firm")
        try_both(ada, tunde, "Two evenings", bring("2027-01-05"), bring("2027-01-06"))
        try_both(ada, tunde, "One trade", "UPDATE trades SET quantity = 500 WHERE trade = 100001", "UPDATE trades SET quantity = 700 WHERE trade = 100001")
        print("  the trade has a quantity of", *tunde.execute("SELECT quantity FROM trades WHERE trade = 100001").fetchone())
        tunde.close()
        ada.close()
        os.chdir(home)


if __name__ == "__main__":
    main()
