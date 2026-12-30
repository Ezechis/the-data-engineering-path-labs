"""Is a check any good?

    python any_good.py rang        how often did each one ring, and how often was something wrong?
    python any_good.py small       how small may a mistake be, before nobody notices it on the same evening?
"""

import csv
import random
import sys
from datetime import date
from pathlib import Path

import duckdb
from look import DATABASE, all_checks, days_to_look_at, look

TRIES = 60
WRONG_BY = (0.5, 1, 2, 3, 5, 8, 11, 100)              # per cent


def rang(database: duckdb.DuckDBPyConnection) -> None:
    """Compare what rang with what was really wrong."""
    with open("what_was_wrong.csv", encoding="utf-8", newline="") as file:
        wrong = {date.fromisoformat(line["day"]) for line in csv.DictReader(file)}
    days = days_to_look_at(database, "all")
    noticed = set()
    print(f"{'':<26}{'rang on':>9}{'wrong that day':>16}{'wrong the day before':>22}")
    for check in all_checks() + all_checks("unusual"):
        rings = [place for place, day in enumerate(days) if look(database, [check], day)]
        right = [days[place] for place in rings if days[place] in wrong]
        late = [place for place in rings if days[place] not in wrong and days[place - 1] in wrong]
        noticed.update(right)
        print(f"{check.name:<26}{len(rings):>9}{len(right):>16}{len(late):>22}")
    print(f"{len(wrong)} days were wrong, and {len(noticed & wrong)} of them were noticed on the same day")


def small(database: duckdb.DuckDBPyConnection) -> None:
    """Make one price a little wrong, again and again, and ask the checks of that evening."""
    dice = random.Random(7)
    checks = [check for check in all_checks() if check.if_not == "put aside"]      # the others do not look at a price
    good = [day for (day,) in database.execute("SELECT day FROM evenings WHERE outcome = 'let in' ORDER BY day").fetchall()]
    companies = [symbol for (symbol,) in database.execute("SELECT symbol FROM companies ORDER BY symbol").fetchall()]
    print("wrong by        noticed")
    for per_cent in WRONG_BY:
        noticed = 0
        for _ in range(TRIES):
            times = 1 + dice.choice([1, -1]) * per_cent / 100
            database.execute("BEGIN")
            day, symbol = dice.choice(good), dice.choice(companies)
            database.execute("UPDATE came SET close = close * ? WHERE day = ? AND symbol = ?", [times, day, symbol])
            noticed += bool(look(database, checks, day))
            database.execute("ROLLBACK")
        print(f"{per_cent:>5} per cent {noticed:>4} of {TRIES}")


if __name__ == "__main__":
    what = {"rang": rang, "small": small}.get(sys.argv[-1])
    if what is None:
        sys.exit(__doc__)
    if not Path(DATABASE).exists():
        sys.exit("There is no database yet: bash begin.sh, and then python let_in.py all")
    with duckdb.connect(DATABASE) as opened:
        what(opened)
