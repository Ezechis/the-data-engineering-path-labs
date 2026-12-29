"""Play a week of evenings with a question of your own, and see whether a visit is missed.

    python yours.py mine/new_visits.sql

Your question asks the table `visits` for what is new. $mark in it is the newest came_at that we have. The program
asks it on five evenings at five, keeps each visit once, and looks at the end whether somebody is not in our book.
"""

import sys
from datetime import datetime
from pathlib import Path

import duckdb

BOOK = Path(__file__).resolve().parent / "data" / "visits.csv"
EVENINGS = [datetime(2027, 1, day, 17) for day in range(4, 9)]
LONG_AGO = datetime(2027, 1, 1)
AT_THAT_MOMENT = """
    CREATE OR REPLACE TABLE visits AS
    SELECT visit_no, came_at::TIMESTAMP AS came_at, why FROM read_csv($book, all_varchar = true)
    WHERE saved_at::TIMESTAMP <= $moment"""


def ask(question: str, desk, moment: datetime, mark: datetime) -> list[tuple]:
    """Ask the front desk's book as it was at one moment."""
    desk.execute(AT_THAT_MOMENT, {"book": BOOK.as_posix(), "moment": moment})
    found = desk.execute(question, {"mark": mark})
    names, rows = [column[0] for column in found.description], found.fetchall()
    if sorted(names) != ["came_at", "visit_no", "why"]:
        raise ValueError(f"it has to return visit_no, came_at and why, and it returns {', '.join(names)}")
    return [(row[names.index("visit_no")], row[names.index("came_at")]) for row in rows]


def fault(question: str) -> tuple[str, int, int]:
    """Return what is not right yet, or nothing, and how many visits and how many rows came."""
    if "$mark" not in question:
        return "There is no $mark in it, so it cannot know what you have already.", 0, 0
    ours, mark, rows, whole = {}, LONG_AGO, 0, True
    with duckdb.connect() as desk:
        for number, evening in enumerate(EVENINGS):
            came = ask(question, desk, evening, mark)
            in_the_book = desk.execute("SELECT count(*) FROM visits").fetchone()[0]
            rows, whole = rows + len(came), whole and (number == 0 or len(came) == in_the_book)
            ours |= dict(came)
            mark = max(ours.values(), default=mark)
        missed = desk.execute("""
            SELECT visit_no, came_at::TIMESTAMP, saved_at::TIMESTAMP FROM read_csv($book, all_varchar = true)
            WHERE NOT list_contains($ours, visit_no) AND saved_at::TIMESTAMP <= $last ORDER BY came_at""",
            {"book": BOOK.as_posix(), "ours": list(ours), "last": EVENINGS[-1]}).fetchall()
    if missed:
        visit, came_at, saved_at = missed[0]
        return (f"{len(missed)} missed.\n{visit} came on {came_at:%A at %H:%M}, and was written down on "
                f"{saved_at:%A at %H:%M}. Your question never saw it."), len(ours), rows
    if whole:
        return f"None is missed, but you took the whole book every evening, {rows} rows for {len(ours)} visits.", len(ours), rows
    return "", len(ours), rows


def main(file: str) -> int:
    """Say whether the question misses nobody. The exit code is 1 if it does."""
    path = Path(file).expanduser()
    if not path.is_file():
        print(f"There is no file {path}")
        return 1
    try:
        found, visits, rows = fault(path.read_text(encoding="utf-8").strip().rstrip(";"))
    except (duckdb.Error, ValueError) as problem:
        found, visits, rows = str(problem).splitlines()[0], 0, 0
    print(f"{path.name}: NOT YET. {found}" if found
          else f"{path.name}: five evenings, {visits} visits, and none is missed. {rows} rows came for them")
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]) if len(sys.argv) == 2 else __doc__)
