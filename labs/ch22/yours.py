"""Look at the nasty rows that you have written. Do they catch the mistakes of three colleagues?

    python yours.py ~/naija-markets/mine/nasty_rows.sql

The four questions in colleagues/ have the same first line, and only right.sql keeps its word. Your rows go into
empty tables. They catch a question if it then says something else than right.sql does.
"""

import sys
from pathlib import Path

import duckdb

LAB = Path(__file__).resolve().parent
HINTS = {
    "bola": "Read its WHERE. What would have to be true of a trade that gets in, and should not?",
    "emeka": "Read its WHERE. Count the days in March, and look at the last one",
    "folake": "Read its sum. Which price would come out changed?",
}


def says(database: duckdb.DuckDBPyConnection, name: str) -> list[tuple]:
    """Return what one of the four questions answers."""
    return database.execute((LAB / f"colleagues/{name}.sql").read_text(encoding="utf-8")).fetchall()


def caught(rows: str) -> dict[str, bool]:
    """Say of each colleague whether these rows make the question give itself away."""
    database = duckdb.connect()
    database.execute((LAB / "tables.sql").read_text(encoding="utf-8"))
    database.execute(rows)
    right = says(database, "right")
    return {name: says(database, name) != right for name in HINTS}


def main(file: str) -> int:
    """Say who is caught. The exit code is 1 if anybody gets away."""
    path = Path(file).expanduser()
    if not path.is_file():
        print(f"There is no file {file}")
        return 1
    try:
        result = caught(path.read_text(encoding="utf-8"))
    except duckdb.Error as problem:
        print(f"{path.name}: NOT YET. The tables refuse your rows. {str(problem).strip()}")
        return 1
    for name, is_caught in result.items():
        print(f"{name}.sql {'is caught' if is_caught else f'gets away. {HINTS[name]}'}")
    print(f"{path.name} {'works' if all(result.values()) else 'is NOT YET nasty enough'}. "
          f"{sum(result.values())} of {len(result)} are caught")
    return 0 if all(result.values()) else 1


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:]) if len(sys.argv) == 2 else __doc__)
