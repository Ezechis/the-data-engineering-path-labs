"""Make the tables of the star from their queries, look at each one, and let them take the place of the old ones together.

    python materialize.py                        the tables in star/order.txt, in that order
    python materialize.py mine/my_table.sql      the same, and then one more
    python materialize.py --in OTHER.duckdb      the same, in another database

The first lines of each query say what is expected of its table:

    -- table: fact_trades
    -- one row is: trade_id
    -- never blank: side, quantity, naira
    -- points at: day in dim_day, client_key in dim_client
    -- adds up: naira = SELECT sum(quantity * price_ngn) FROM trades

If one table is not as it should be, the program says why. Then all the tables stay as they were, and the code is 1.
"""

import re
import sys
from dataclasses import dataclass
from pathlib import Path

import duckdb

DATABASE = "year.duckdb"
ORDER = Path("star/order.txt")


@dataclass(frozen=True)
class Dataset:
    """A table, the query that makes it, and what is expected of it."""

    table: str
    key: list[str]
    never_blank: list[str]
    points_at: list[tuple[str, str]]
    adds_up: tuple[str, str] | None
    query: str


def read(text: str) -> Dataset:
    """Return what a file of the folder star/ says."""
    said = dict(re.findall(r"^-- (table|one row is|never blank|points at|adds up): (.+)$", text, re.MULTILINE))
    if not {"table", "one row is"} <= said.keys():
        raise ValueError("the first lines have to say \"-- table: …\" and \"-- one row is: …\"")

    def words(name: str) -> list[str]:
        return [word.strip() for word in said.get(name, "").split(",") if word.strip()]

    points_at = [tuple(pointer.split(" in ")) for pointer in words("points at")]
    adds_up = tuple(said["adds up"].split(" = ", 1)) if "adds up" in said else None
    return Dataset(said["table"].strip(), words("one row is"), words("never blank"), points_at, adds_up, text)


def faults(database, wanted: Dataset) -> list[str]:
    """Return what is wrong with a table that has been made, in words."""
    def ask(sql: str):
        return database.execute(sql).fetchone()[0]

    table, key = wanted.table, ", ".join(wanted.key)
    if not ask(f"SELECT count(*) FROM {table}"):
        return ["it is empty"]
    found = []
    twice = ask(f"SELECT count(*) FROM (SELECT {key} FROM {table} GROUP BY {key} HAVING count(*) > 1)")
    if twice:
        found.append(f"one row is not one {key}: {twice} of them come more than once")
    pointers = [column for column, _ in wanted.points_at]
    for column in dict.fromkeys([*wanted.key, *wanted.never_blank, *pointers]):
        blank = ask(f"SELECT count(*) FROM {table} WHERE {column} IS NULL")
        if blank:
            found.append(f"{column} is blank in {blank} rows")
    for column, other in wanted.points_at:
        astray = ask(f"SELECT count(*) FROM {table} AS t WHERE t.{column} IS NOT NULL"
                     f" AND NOT EXISTS (FROM {other} AS o WHERE o.{column} = t.{column})")
        if astray:
            found.append(f"{column} points at nothing in {other}, in {astray} rows")
    if wanted.adds_up:
        column, query = wanted.adds_up
        ours, theirs = ask(f"SELECT sum({column}) FROM {table}"), ask(query)
        if ours != theirs:
            found.append(f"{column} adds up to {ours:,}, and it should be {theirs:,}")
    return found


def make(database, file: Path) -> list[str]:
    """Make one table and look at it. Print what it is, and return its faults."""
    name = file.stem
    try:
        wanted = read(file.read_text(encoding="utf-8"))
        name = wanted.table
        database.execute(f"CREATE OR REPLACE TABLE {name} AS\n{wanted.query}")
        found = faults(database, wanted)
        rows = database.execute(f"SELECT count(*) FROM {name}").fetchone()[0]
    except (duckdb.Error, ValueError) as problem:
        found = [str(problem).splitlines()[0]]
    if found:
        print(f"{name}: REFUSED")
        for sentence in found:
            print(f"  {sentence}")
    else:
        print(f"{name:<14}{rows:>5} rows, one for each {', '.join(wanted.key)}")
    return found


def the_star() -> list[Path]:
    """Return the files of the star, in the order in which they are made."""
    names = [line for line in ORDER.read_text(encoding="utf-8").splitlines() if line and not line.startswith("#")]
    return [ORDER.parent / f"{name}.sql" for name in names]


def main(*words: str) -> int:
    """Make all the tables in one transaction. The first fault takes everything back."""
    place, more = (words[1], words[2:]) if words[:1] == ("--in",) else (DATABASE, words)
    with duckdb.connect(place) as database:
        database.execute("BEGIN")
        for file in [*the_star(), *map(Path, more)]:
            if make(database, file):
                database.execute("ROLLBACK")
                print("All the tables are as they were before.")
                return 1
        database.execute("COMMIT")
    return 0


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:]))
