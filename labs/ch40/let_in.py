"""Let in what is good, put aside what is doubtful, and hold back a whole list if too much of it is.

    python let_in.py 2026-12-08        one evening
    python let_in.py all               every evening, from the first

What a person has decided is in decisions.csv. It is read every time, so nothing has to be decided twice.
"""

import csv
import sys
from collections import Counter
from datetime import date
from pathlib import Path

import duckdb
from look import DATABASE, Check, Finding, all_checks, days_to_look_at, look

MOST_ASIDE = 2              # of twenty companies. If it is more, the list is wrong, and not the rows
DECISIONS = Path("decisions.csv")
TABLES = """
CREATE TABLE IF NOT EXISTS prices (day DATE, symbol VARCHAR, close DECIMAL(12,2), shares BIGINT, PRIMARY KEY (day, symbol));
CREATE TABLE IF NOT EXISTS aside (day DATE, symbol VARCHAR, close DECIMAL(12,2), shares BIGINT, why VARCHAR, settled VARCHAR);
CREATE TABLE IF NOT EXISTS evenings (day DATE PRIMARY KEY, outcome VARCHAR, came INTEGER, let_in INTEGER, aside INTEGER, by_hand INTEGER, why VARCHAR);
"""
Decisions = dict[tuple[date, str], dict[str, str]]


def read_decisions() -> Decisions:
    """Return what somebody has decided: about one company on one day, or, with a star, about a whole list."""
    if not DECISIONS.exists():
        return {}
    with DECISIONS.open(encoding="utf-8", newline="") as file:
        return {(date.fromisoformat(line["day"]), line["symbol"]): line for line in csv.DictReader(file)}


def outcome(found: list[Finding], doubtful: dict[str, Finding], anyway: bool) -> tuple[str, str]:
    """Say what happens to a list, and why. "Anyway" means that a person has looked at it, and said yes."""
    whole = [finding.what for finding in found if finding.check.if_not == "hold back"]
    if whole == ["no list"]:
        return "did not come", ""
    if whole and not anyway:
        return "held back", whole[0]
    if len(doubtful) > MOST_ASIDE and not anyway:
        return "held back", f"{len(doubtful)} rows are doubtful"
    return ("let in, not all", ", ".join(doubtful)) if doubtful else ("let in", "")


def put(database: duckdb.DuckDBPyConnection, table: str, rows: list[tuple]) -> None:
    """Put all these rows into a table, in one go."""
    if rows:
        places = ", ".join(["(" + ", ".join("?" * len(rows[0])) + ")"] * len(rows))
        database.execute(f"INSERT INTO {table} VALUES {places}", [value for row in rows for value in row])


def one_evening(database: duckdb.DuckDBPyConnection, checks: list[Check], day: date, decisions: Decisions) -> str:
    """Look at one list, and put every row of it where it belongs."""
    rows = database.execute("SELECT DISTINCT symbol, close, shares FROM came WHERE day = ? ORDER BY ALL", [day]).fetchall()
    shares_of = {symbol: shares for symbol, _, shares in rows}
    found = look(database, checks, day)
    doubted = {finding.symbol: finding for finding in found if finding.symbol and finding.check.if_not == "put aside"}
    decided = {symbol: line for (its_day, symbol), line in decisions.items() if its_day == day}
    still_open = {symbol: finding for symbol, finding in doubted.items() if symbol not in decided}
    what, why = outcome(found, still_open, "*" in decided)

    good, aside, by_hand = [], [], []
    if what.startswith("let in"):
        good = [(day, symbol, close, shares) for symbol, close, shares in rows if symbol not in doubted]
        aside = [(day, symbol, close, shares, doubted[symbol].what, decided.get(symbol, {}).get("why"))
                 for symbol, close, shares in rows if symbol in doubted]
        by_hand = [(day, symbol, line["close"], shares_of.get(symbol)) for symbol, line in decided.items() if symbol != "*"]
    for table in ("prices", "aside", "evenings"):
        database.execute(f"DELETE FROM {table} WHERE day = ?", [day])
    put(database, "prices", good + by_hand)
    put(database, "aside", aside)
    put(database, "evenings", [(day, what, len(rows), len(good), len(aside), len(by_hand), why)])
    return what


def main(asked: str) -> None:
    """Go through the evenings, and say what became of them."""
    with duckdb.connect(DATABASE) as database:
        database.execute(TABLES)
        checks, decisions = all_checks(), read_decisions()
        database.execute("BEGIN")                          # all of it happens, or nothing
        became = Counter(one_evening(database, checks, day, decisions) for day in days_to_look_at(database, asked))
        database.execute("DELETE FROM evenings WHERE day NOT IN (SELECT day FROM open_days)")
        database.execute("COMMIT")
    for what, evenings in sorted(became.items()):
        print(f"{evenings:>3}  {what}")


if __name__ == "__main__":
    main(sys.argv[1]) if len(sys.argv) == 2 else sys.exit(__doc__)
