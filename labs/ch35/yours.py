"""Run a load of your own twice, in the wrong order, and with the light going out, and see whether its table is still right.

    python yours.py mine/visits_day.sql

Your file makes one day, $day, of the table visits_by_day (day, why, visits) from the table
visits (visit_no, came_at, why). The program works in a database of its own, and changes nothing of yours.
"""

import sys
import tempfile
from datetime import date
from pathlib import Path

import duckdb

BOOK = Path(__file__).resolve().parent / "data" / "visits.csv"
DAYS = [date(2027, 1, day) for day in range(4, 9)]
BEGIN = """
    CREATE TABLE visits AS SELECT visit_no, came_at::TIMESTAMP AS came_at, why FROM read_csv($book, all_varchar = true);
    CREATE TABLE visits_by_day (day DATE, why VARCHAR, visits INTEGER)"""
RIGHT = "SELECT came_at::DATE AS day, why, count(*)::INTEGER FROM visits WHERE came_at::DATE = $day GROUP BY ALL ORDER BY why"
THERE = "SELECT day, why, visits FROM visits_by_day WHERE day = $day ORDER BY ALL"
ALONE = """
    SELECT min(visit_no), came_at::DATE, why FROM visits GROUP BY ALL HAVING count(*) = 1 ORDER BY 2, 1 LIMIT 1"""


class NotYet(Exception):
    """Something is not right yet, and this says what."""


def do(database, statements, day: date) -> None:
    """Type the statements for one day, as you would at the prompt."""
    for statement in statements:
        database.execute(statement, {"day": day} if "day" in statement.named_parameters else None)


def look(database, day: date, when: str) -> None:
    """Hold one day against what the visitors' book says."""
    right, there = (database.execute(question, {"day": day}).fetchall() for question in (RIGHT, THERE))
    if right == there:
        return
    if not there:
        raise NotYet(f"{when}, and {day:%A} is empty.")
    whys = [why for _, why, _ in there]
    for why in whys:
        if whys.count(why) > 1:
            raise NotYet(f"{when}, and now {day:%A} has the line \"{why}\" {whys.count(why)} times.")
    for _, why, visits in there:
        wanted = [row[2] for row in right if row[1] == why]
        if [visits] != wanted:
            raise NotYet(f"{when}. For {day:%A}, the table says \"{why}\": {visits}, and the book says {wanted[0] if wanted else 0}.")
    raise NotYet(f"{when}, and lines of {day:%A} are missing.")


def try_it(statements, folder: str) -> None:
    """Do everything to it that can happen in a bad week."""
    place = f"{folder}/visits.duckdb"
    with duckdb.connect(place) as database:
        for statement in BEGIN.split(";"):
            database.execute(statement, {"book": BOOK.as_posix()} if "$book" in statement else None)
        for day in DAYS:
            do(database, statements, day)
            look(database, day, "It ran once")
        do(database, statements, DAYS[0])
        look(database, DAYS[0], "It ran a second time")
        for day in reversed(DAYS):
            do(database, statements, day)
        for day in DAYS:
            look(database, day, "The week was run again, Friday first")
        visit, day, _ = database.execute(ALONE).fetchone()
        database.execute("DELETE FROM visits WHERE visit_no = $1", [visit])
        do(database, statements, day)
        look(database, day, f"Mrs Akpan struck out visit {visit}, and it ran again")
    for number in range(1, len(statements)):
        dark = duckdb.connect(place)
        do(dark, statements[:number], DAYS[2])
        dark.close()                                    # nobody has said COMMIT, unless you have
        with duckdb.connect(place) as database:
            look(database, DAYS[2], f"The light went out after statement {number} of {len(statements)}")


def main(file: str) -> int:
    """Say whether the load can be run again. The exit code is 1 if it cannot."""
    path = Path(file).expanduser()
    if not path.is_file():
        print(f"There is no file {path}")
        return 1
    try:
        statements = duckdb.extract_statements(path.read_text(encoding="utf-8"))
        if not any("day" in statement.named_parameters for statement in statements):
            raise NotYet("There is no $day in it, so nobody can tell it which day to make.")
        with tempfile.TemporaryDirectory() as folder:
            try_it(statements, folder)
    except (NotYet, duckdb.Error) as problem:
        print(f"{path.name}: NOT YET. {str(problem).splitlines()[0]}")
        return 1
    print(f"{path.name}: run twice, in the wrong order, after a correction, and in the dark. It is right each time")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]) if len(sys.argv) == 2 else __doc__)
