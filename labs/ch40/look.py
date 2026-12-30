"""Look at the lists before anybody else does.

    python look.py 2026-11-12          one day
    python look.py all                 every day on which the exchange was open
    python look.py all CHECK.sql       one check, on every day

Each file in checks/ is one question. Its answer should be empty. The exit code is 1 if one is not.
"""

import sys
from collections.abc import Iterable
from dataclasses import dataclass
from datetime import date
from pathlib import Path

import duckdb

DATABASE = "lists.duckdb"
FOLLOWS = ("put aside", "hold back", "say so")


@dataclass(frozen=True)
class Check:
    """One question, and what has to be done if the answer is not empty."""

    name: str
    about: str
    looks_at: str
    if_not: str
    query: str


@dataclass(frozen=True)
class Finding:
    """One thing that a check has found. Without a symbol, it is about the whole list."""

    day: date
    check: Check
    symbol: str | None
    what: str


def read_check(path: Path) -> Check:
    """Read one check. Its first lines say what it is about."""
    lines = path.read_text(encoding="utf-8").splitlines()
    said = dict(line[3:].split(": ", 1) for line in lines if line.startswith("-- ") and ": " in line)
    missing = [word for word in ("about", "looks at", "if not") if word not in said]
    if missing or said["if not"] not in FOLLOWS:
        raise SystemExit(f"{path.name}: say what it is about, what it looks at, and one of {', '.join(FOLLOWS)}")
    query = "\n".join(line for line in lines if not line.startswith("-- "))
    return Check(path.stem, said["about"], said["looks at"], said["if not"], query)


def all_checks(folder: str = "checks") -> list[Check]:
    """Read every check, in the order of the names."""
    return [read_check(path) for path in sorted(Path(folder).glob("*.sql"))]


def look(database: duckdb.DuckDBPyConnection, checks: Iterable[Check], day: date) -> list[Finding]:
    """Ask every question about one day."""
    return [Finding(day, check, symbol, what) for check in checks
            for symbol, what in sorted(database.execute(check.query, {"day": day}).fetchall(), key=str)]


def days_to_look_at(database: duckdb.DuckDBPyConnection, asked: str) -> list[date]:
    """Return the day that was asked for, or all of them."""
    if asked != "all":
        return [date.fromisoformat(asked)]
    return [day for (day,) in database.execute("SELECT day FROM open_days ORDER BY day").fetchall()]


def shown(found: list[Finding]) -> str:
    """Say what one check has found on one day, in one line, however much it is."""
    first = found[0]
    names = [finding.symbol for finding in found if finding.symbol]
    text = f"{names[0]} {first.what}" if names else first.what
    more = f", and {len(names) - 1} more" if len(names) > 1 else ""
    return f"{first.day}  {first.check.if_not:<9}  {first.check.name:<24}  {text}{more}"


def main(asked: str, only: str = "") -> int:
    """Print what the checks have found."""
    checks = [read_check(Path(only))] if only else all_checks()
    with duckdb.connect(DATABASE, read_only=True) as database:
        days = days_to_look_at(database, asked)
        found = [look(database, [check], day) for day in days for check in checks]
    for findings in filter(None, found):
        print(shown(findings))
    ringing = len({findings[0].day for findings in found if findings})
    print(f"{len(checks)} check{'s' * (len(checks) > 1)}, {len(days)} day{'s' * (len(days) > 1)}: something on {ringing} of them")
    return 1 if ringing else 0


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:]) if len(sys.argv) in (2, 3) else __doc__)
