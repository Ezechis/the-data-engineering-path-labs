"""Look at an evening before anybody uses it. Each file in checks/evening/ is a question, and its answer should be empty.

    python src/look.py 2027-02-01      one evening
    python src/look.py all             every evening of which we have the exchange's totals

"hold back" stops what comes after it: the exit code is 1. "say so" is printed, and the evening goes on.
docs/looking.md says what to do then.
"""

import sys
from dataclasses import dataclass
from datetime import date
from pathlib import Path

import duckdb
import land

DATABASE = "work/markets.duckdb"
CHECKS = Path("checks/evening")
ANSWERED = Path("docs/put-aside.csv")
FOLLOWS = ("hold back", "say so")
MARKET = {"day": "DATE", "symbol": "VARCHAR", "deals": "BIGINT", "shares": "BIGINT", "naira": "DECIMAL(18,2)"}
ASIDE = {"day": "DATE", "line_no": "VARCHAR", "line": "VARCHAR"}
ANSWERS = {"day": "DATE", "line_no": "VARCHAR", "asked_by": "VARCHAR", "answer": "VARCHAR"}


@dataclass(frozen=True, slots=True)
class Check:
    """One question, and what follows if its answer is not empty."""

    name: str
    if_not: str
    query: str


def read_check(path: Path) -> Check:
    """Read one check. A line in it says what follows."""
    lines = path.read_text(encoding="utf-8").splitlines()
    follows = [line.removeprefix("-- if not: ") for line in lines if line.startswith("-- if not: ")]
    if len(follows) != 1 or follows[0] not in FOLLOWS:
        raise ValueError(f"{path.name} does not say what follows: {' or '.join(FOLLOWS)}")
    return Check(path.stem, follows[0], "\n".join(line for line in lines if not line.startswith("--")))


def lay_out(database: duckdb.DuckDBPyConnection) -> None:
    """Lay what is not in the database beside it: the exchange's totals, what was put aside, and what was answered."""
    places = {"market": (list(land.newest("market_days").values()), MARKET),
              "aside": (list(land.newest("market_aside").values()), ASIDE),
              "answered": ([ANSWERED.as_posix()] if ANSWERED.exists() else [], ANSWERS)}
    for table, (files, columns) in places.items():
        described = ", ".join(f"{name} {kind}" for name, kind in columns.items())
        database.execute(f"CREATE TEMP TABLE {table} ({described})")
        if files:
            database.execute(f"INSERT INTO {table} FROM read_csv($files, header = true, columns = $columns)",
                             {"files": files, "columns": columns})


def look(database: duckdb.DuckDBPyConnection, checks: list[Check], evening: date) -> list[tuple[Check, str]]:
    """Ask every question about one evening. Return what should not be there."""
    return [(check, str(what)) for check in checks
            for (what,) in database.execute(check.query, {"evening": evening}).fetchall()]


def main(asked: str) -> int:
    """Print what was found. The exit code is 1 if an evening has to be held back."""
    try:
        checks = [read_check(path) for path in sorted(CHECKS.glob("*.sql"))]
        with duckdb.connect(DATABASE, read_only=True) as database:
            lay_out(database)
            evenings = [date.fromisoformat(asked)] if asked != "all" else [
                day for (day,) in database.execute("SELECT DISTINCT day FROM market ORDER BY day").fetchall()]
            found = [(evening, check, what) for evening in evenings for check, what in look(database, checks, evening)]
    except (ValueError, OSError, duckdb.Error) as problem:
        print(f"REFUSED: {str(problem).splitlines()[0]}", file=sys.stderr)
        return 1
    for evening, check, what in found:
        print(f"{evening}  {check.if_not:<9}  {check.name}: {what}")
    held = sorted({str(evening) for evening, check, _ in found if check.if_not == "hold back"})
    print(f"{len(checks)} questions about {len(evenings)} evening{'s' * (len(evenings) != 1)}, "
          f"to be held back: {', '.join(held) or 'none'}")
    return 1 if held else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]) if len(sys.argv) == 2 else __doc__)
