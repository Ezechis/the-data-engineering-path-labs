"""Look at a table of your own: is it as you say it is, and would you notice if something went wrong with it?

    python yours.py mine/my_table.sql              it asks work/markets.duckdb, or year.duckdb if there is no such file
    python yours.py mine/my_table.sql DATABASE     or the database that you name

Your file has the same first lines as the files in star/. The program makes the table, looks at it, and then does
three kinds of damage to it: it takes a row out, puts a row in twice, and lets a row point at nothing. Each time, your
own lines should notice. At the end everything is taken back, and nothing in the database has changed.
"""

import sys
from pathlib import Path

import duckdb
from materialize import Dataset, faults, read


def accidents(wanted: Dataset) -> list[tuple[str, str]]:
    """Return what can happen to the table: in words, and in SQL."""
    table, key = wanted.table, ", ".join(wanted.key)
    one = f"SELECT rowid FROM {table} ORDER BY {key} LIMIT 1"
    return [
        ("One row was taken out", f"DELETE FROM {table} WHERE rowid IN ({one})"),
        ("One row was put in twice", f"INSERT INTO {table} SELECT * FROM {table} ORDER BY {key} LIMIT 1"),
        *((f"In one row, {column} is blank", f"UPDATE {table} SET {column} = NULL WHERE rowid IN ({one})")
          for column, _ in wanted.points_at),
    ]


def fault(text: str, database) -> str:
    """Return the first thing that is not right yet, or nothing. The database stays as it was."""
    def make() -> list[str]:
        database.execute(f"CREATE OR REPLACE TABLE {wanted.table} AS\n{wanted.query}")
        return faults(database, wanted)

    database.execute("BEGIN")
    try:
        wanted = read(text)
        found = make()
        if found:
            return f"{wanted.table}: {found[0]}."
        if not wanted.points_at:
            return "It points at no other table. Let it have at least one word from the star."
        for what, damage in accidents(wanted):
            make()
            database.execute(damage)
            if not faults(database, wanted):
                return f"{what}, and none of your lines noticed."
        return ""
    except (duckdb.Error, ValueError) as problem:
        return str(problem).splitlines()[0]
    finally:
        database.execute("ROLLBACK")


def main(file: str, database: str = "") -> int:
    """Say whether the table is good and well guarded. The exit code is 1 if it is not."""
    path = Path(file).expanduser()
    project = Path("work/markets.duckdb")
    opened = Path(database) if database else project if project.is_file() else Path("year.duckdb")
    for needed in (path, opened):
        if not needed.is_file():
            print(f"There is no file {needed}")
            return 1
    with duckdb.connect(str(opened)) as connection:
        found = fault(path.read_text(encoding="utf-8"), connection)
    print(f"{path.name}: NOT YET. {found}" if found else f"{path.name}: it is as you say, and your lines notice every accident")
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:]) if len(sys.argv) in (2, 3) else __doc__)
