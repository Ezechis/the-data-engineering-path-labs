"""Look at your own checks: are they quiet on a good file, and do they ring when something happens to it?

    python yours.py sample/first_try
    python yours.py ~/naija-markets/mine/checks40

The folder has a file mine.csv, one file for each check, and any other CSV file that the checks need. Each CSV file
becomes a table with the name of the file. The program damages a copy in the memory. Your files stay as they are.
"""

import sys
from pathlib import Path

import duckdb
from look import Check, read_check

NUMBERS = ("BIGINT", "DOUBLE", "INTEGER", "DECIMAL")


def rings(database: duckdb.DuckDBPyConnection, checks: list[Check]) -> list[str]:
    """Return the names of the checks whose answer is not empty."""
    return [check.name for check in checks if database.execute(check.query).fetchall()]


def accidents(database: duckdb.DuckDBPyConnection) -> list[tuple[str, list[tuple[str, str]]]]:
    """Return what may happen to a file: a name, and the ways in which it can happen, in words and in SQL."""
    columns = [(name, kind) for name, kind, *_ in database.execute("DESCRIBE mine").fetchall()]
    rows = database.execute("SELECT count(*) FROM mine").fetchone()[0]
    one = f"WHERE rowid = {rows // 2}"
    numbers = [name for name, kind in columns if kind.startswith(NUMBERS)]
    return [
        ("a row is there twice", [("", f"INSERT INTO mine SELECT * FROM mine {one}")]),
        ("half of the rows are gone", [("", f"DELETE FROM mine WHERE rowid >= {rows // 2}")]),
        ("a value is blank", [(name, f'UPDATE mine SET "{name}" = NULL {one}') for name, _ in columns]),
        ("a point has slipped", [(name, f'UPDATE mine SET "{name}" = "{name}" * 100 {one}') for name in numbers]),
    ]


def fault(database: duckdb.DuckDBPyConnection, checks: list[Check]) -> tuple[str, list[str]]:
    """Return the first thing that is not good enough, or nothing, and what nobody would notice."""
    if len(checks) < 3:
        return f"There are {len(checks)} checks, and three is the least", []
    loud = rings(database, checks)
    if loud:
        return f"{loud[0]} rings, and nothing has happened to the file yet", []
    unseen = []
    for what, ways in accidents(database):
        missed = []
        for where, damage in ways:
            database.execute("BEGIN")
            database.execute(damage)
            if not rings(database, checks):
                missed.append(where)
            database.execute("ROLLBACK")
        if len(missed) == len(ways):
            return f"{what[0].upper()}{what[1:]}, and none of your checks rings", []
        unseen += [f"{what} in {where}" for where in missed]
    return "", unseen


def main(folder: str) -> int:
    """Say whether the checks are good. The exit code is 1 if they are not."""
    path = Path(folder).expanduser()
    if not (path / "mine.csv").is_file():
        print(f"There is no file {path.as_posix()}/mine.csv")
        return 1
    with duckdb.connect() as database:
        for table in sorted(path.glob("*.csv")):
            database.execute(f'CREATE TABLE "{table.stem}" AS FROM read_csv(?)', [str(table)])
        try:
            found, unseen = fault(database, [read_check(check) for check in sorted(path.glob("*.sql"))])
        except duckdb.Error as problem:
            found, unseen = str(problem).splitlines()[0], []
    print(f"{path.name}: NOT YET. {found}." if found else f"{path.name}: quiet on a good file, and each kind of accident is noticed.")
    for missed in unseen:
        print(f"   Nobody would notice: {missed}")
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]) if len(sys.argv) == 2 else __doc__)
