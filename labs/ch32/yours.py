"""Look at a query of your own: how many clients lived in each city on one day?

    python yours.py mine/clients_on.sql

The query asks the table dim_client, and returns two columns: the city, and the number of clients. Write the day as
DATE '2026-03-15', wherever you need it. This program puts other days in its place, and asks a small history that it
has made up, with five clients. Your own database is not needed, and not touched.
"""

import sys
from pathlib import Path

import duckdb

DAY = "DATE '2026-03-15'"
HISTORY = """
    CREATE TABLE dim_client AS
    SELECT client_key, client_no, client, city, 2 AS risk_profile,
           CAST(valid_from AS DATE) AS valid_from, CAST(valid_until AS DATE) AS valid_until,
           valid_until = '9999-12-31' AS is_newest
    FROM (VALUES
        (1, '1', 'Ini',    'Uyo', '2026-01-01', '2026-03-14'),
        (2, '1', 'Ini',    'Jos', '2026-03-14', '9999-12-31'),
        (3, '2', 'Dung',   'Jos', '2026-01-01', '9999-12-31'),
        (4, '3', 'Nsikak', 'Uyo', '2026-05-01', '9999-12-31'),
        (5, '4', 'Pam',    'Jos', '2026-01-01', '2026-06-01'),
        (6, '5', 'Dung',   'Jos', '2026-06-15', '9999-12-31')
    ) AS v (client_key, client_no, client, city, valid_from, valid_until)"""
CASES = [
    ("2026-03-13", {"Uyo": 1, "Jos": 2}, "the day before Ini moves"),
    ("2026-03-14", {"Jos": 3}, "the day on which Ini moves from Uyo to Jos"),
    ("2026-04-30", {"Jos": 3}, "the day before Nsikak becomes a client"),
    ("2026-05-01", {"Jos": 3, "Uyo": 1}, "Nsikak's first day"),
    ("2026-06-01", {"Jos": 2, "Uyo": 1}, "the first day without Pam, who has left"),
    ("2026-12-28", {"Jos": 3, "Uyo": 1}, "today, with two clients who are both called Dung"),
]


def fault(query: str) -> str:
    """Return the first day for which the query is wrong, or nothing."""
    if DAY not in query:
        return f"Write the day as {DAY}, so that other days can be put in its place."
    with duckdb.connect() as database:
        database.execute(HISTORY)
        for day, wanted, what in CASES:
            try:
                rows = database.execute(query.replace(DAY, f"DATE '{day}'")).fetchall()
                got = {city: clients for city, clients in rows}
            except duckdb.Error as problem:
                return f"DuckDB cannot answer it. {str(problem).splitlines()[0]}"
            except ValueError:
                return "It should return two columns: the city, and the number of clients."
            if got != wanted:
                return f"{day}, {what}: there should be {say(wanted)}, and it finds {say(got)}."
    return ""


def say(cities: dict) -> str:
    """Return the cities and their numbers as words."""
    return " and ".join(f"{clients} in {city}" for city, clients in sorted(cities.items(), key=str)) or "nobody"


def main(file: str) -> int:
    """Say whether the query works. The exit code is 1 if it does not."""
    path = Path(file).expanduser()
    if not path.is_file():
        print(f"There is no file {file}")
        return 1
    found = fault(path.read_text(encoding="utf-8"))
    print(f"{path.name}: NOT YET. {found}" if found else f"{path.name} works, on all {len(CASES)} days")
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:]) if len(sys.argv) == 2 else __doc__)
