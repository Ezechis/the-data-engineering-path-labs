"""Sell 500 shares, and pull the plug at three different moments. Nothing here is acted out.

A second Python does the sale. In the middle of it, os._exit stops that Python at once,
with no time to tidy up. That is as near to a power cut as a program can come.
"""

import os
import subprocess
import sys
import tempfile
from pathlib import Path

import duckdb

SHARES = "UPDATE holdings SET quantity = quantity - 500 WHERE client_no = '0004127' AND symbol = 'BETAOIL'"
MONEY = "UPDATE cash SET balance_ngn = balance_ngn + 49000 WHERE client_no = '0004127'"

# Each case is what the second Python does before the power goes.
CASES = {
    "no transaction, cut after the first change": [SHARES],
    "in a transaction, cut after the first change": ["BEGIN", SHARES],
    "in a transaction, cut before COMMIT": ["BEGIN", SHARES, MONEY],
    "in a transaction, cut after COMMIT": ["BEGIN", SHARES, MONEY, "COMMIT"],
}


def sell_and_cut(path: str, case: str) -> None:
    """Do the statements of one case, and stop without closing anything."""
    database = duckdb.connect(path)
    for statement in CASES[case]:
        database.execute(statement)
    os._exit(1)


def after_the_cut(case: str) -> tuple:
    """Make a new database, let the second Python work on it, and return what is left."""
    with tempfile.TemporaryDirectory() as folder:
        path = str(Path(folder) / "brokerage.duckdb")
        with duckdb.connect(path) as database:
            for name in ["tables.sql", "load.sql", "more_tables.sql"]:
                database.execute(Path(name).read_text(encoding="utf-8"))
        subprocess.run([sys.executable, __file__, path, case], check=False)
        with duckdb.connect(path) as database:
            return database.execute("""
                SELECT h.quantity, c.balance_ngn
                FROM holdings AS h JOIN cash AS c ON c.client_no = h.client_no
                WHERE h.client_no = '0004127' AND h.symbol = 'BETAOIL'""").fetchone()


def main() -> None:
    """Show what is left after each cut."""
    for case in CASES:
        shares, money = after_the_cut(case)
        print(f"{case:46} {shares:>4} shares {money:>12,} naira")


if __name__ == "__main__":
    if len(sys.argv) == 3:
        sell_and_cut(sys.argv[1], sys.argv[2])
    main()
