"""Make the history of the clients out of every list in raw/, and put it into a database.

    python src/client_history.py --in work/new.duckdb

Each list goes through the agreement first. The rules are in history.py, and the slips are in the database already.
"""

import sys
from datetime import date
from pathlib import Path

import agree
import duckdb
import history
import land

AGREEMENT = "agreements/clients.json"
LET_IN = Path("work/client_lists")


def let_in(day: str, file: str) -> list[dict] | None:
    """Hold one list against the agreement. Return its rows as text, or nothing if it was refused."""
    copy = LET_IN / f"{day}.parquet"
    if agree.main(AGREEMENT, file, copy.as_posix()) != 0:
        return None
    names = ["client_no", *history.RULES]
    wanted = ", ".join(f"CAST({name} AS VARCHAR)" for name in names)
    return [dict(zip(names, row)) for row in duckdb.execute(f"SELECT {wanted} FROM '{copy.as_posix()}'").fetchall()]


def slips_in(place: str) -> list[history.Slip]:
    """Return the slips of the front desk, in the order in which they were written."""
    with duckdb.connect(place, read_only=True) as database:
        rows = database.execute("SELECT client_no, what, new_value, true_from, told_on FROM slips ORDER BY told_on, slip_no")
        return [history.Slip(*row) for row in rows.fetchall()]


def main(place: str) -> int:
    """Make the history from the beginning. If one list is refused, nothing is written."""
    lists = []
    for day, file in land.newest("clients").items():
        rows = let_in(day, file)
        if rows is None:
            return 1
        lists.append((date.fromisoformat(day), rows))
    lines, reports = history.make(lists, slips_in(place))
    history.show(reports)
    history.write(place, lines)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[2]) if sys.argv[1:2] == ["--in"] and len(sys.argv) == 3 else __doc__)
