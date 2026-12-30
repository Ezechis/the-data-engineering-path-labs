"""One evening's page, made in four ways: nobody looks, or somebody looks before, after, or both.

    python before_after.py

The page has one line for each company, with its sector, its closing price, and the money of the day.
"""

from datetime import date

import duckdb
from look import DATABASE

# The list may have two rows for a company. The page takes the last one.
BUILD = """
CREATE OR REPLACE TABLE new_page AS
WITH last_row AS (
    SELECT * FROM came WHERE day = $day
    QUALIFY row_number() OVER (PARTITION BY symbol ORDER BY rowid DESC) = 1
)
SELECT l.symbol, c.sector, l.close, l.naira
FROM last_row AS l
JOIN companies AS c ON c.symbol = l.symbol
"""
BEFORE = "SELECT count(*) = count(DISTINCT symbol) FROM came WHERE day = $day"
AFTER = "SELECT count(*) = count(DISTINCT symbol) AND sum(naira) = (SELECT naira FROM totals WHERE day = $day) FROM new_page"
EVENINGS = [
    ("nothing is wrong", date(2027, 1, 29), ""),
    ("one company has two prices", date(2026, 11, 12), ""),
    ("one company is in two sectors", date(2027, 1, 29), "INSERT INTO companies VALUES ('GREENAGRO', 'Food')"),
]
WAYS = [("nobody", False, False), ("before", True, False), ("after", False, True), ("both", True, True)]


def evening(database: duckdb.DuckDBPyConnection, day: date, before: bool, after: bool) -> str:
    """Make the page of one evening, and say what the readers have in the morning."""
    said = {"day": day}
    if before and not database.execute(BEFORE, said).fetchone()[0]:
        return "stopped before"
    database.execute(BUILD, said)
    if after and not database.execute(AFTER, said).fetchone()[0]:
        return "stopped after"
    money = database.execute(f"SELECT sum(naira) - (SELECT naira FROM totals WHERE day = '{day}') FROM new_page").fetchone()[0]
    prices = database.execute("""SELECT count(*) FROM new_page AS p JOIN came AS next ON next.symbol = p.symbol
        WHERE next.day = (SELECT min(day) FROM came WHERE day > $day) AND next.before <> p.close""", said).fetchone()[0]
    return "WRONG MONEY" if money else "A WRONG PRICE" if prices else "a good page"


def main() -> None:
    """Play each evening in each way. Nothing in the database is changed."""
    with duckdb.connect(DATABASE) as database:
        print(f"{'who looks:':<31}" + "".join(f"{name:<16}" for name, _, _ in WAYS).rstrip())
        for what, day, damage in EVENINGS:
            pages = []
            for _, before, after in WAYS:
                database.execute("BEGIN")
                if damage:
                    database.execute(damage)
                pages.append(evening(database, day, before, after))
                database.execute("ROLLBACK")
            print(f"{what:<31}" + "".join(f"{page:<16}" for page in pages).rstrip())


if __name__ == "__main__":
    main()
