"""Do two questions give the same rows? Compare the answers in both directions.

    python3 side_by_side.py old.sql new.sql
"""

import sys
from pathlib import Path

import duckdb


def only_in_the_first(database, one, other):
    """Return the rows of one answer that the other does not have. ALL counts repeats as well."""
    return database.execute(f"SELECT * FROM ({one}) EXCEPT ALL SELECT * FROM ({other})").fetchall()


def main():
    """Print how many rows are on one side only."""
    first, second = (Path(name).read_text(encoding="utf-8").strip().rstrip(";") for name in sys.argv[1:])
    with duckdb.connect("brokerage.duckdb", read_only=True) as database:
        print("only in the first: ", len(only_in_the_first(database, first, second)))
        print("only in the second:", len(only_in_the_first(database, second, first)))


if __name__ == "__main__":
    main()
