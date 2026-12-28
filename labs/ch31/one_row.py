"""Is one row really one of what you say it is? Count, and name the ones that come more than once.

    python one_row.py TABLE KEY            for example: python one_row.py trade_report trade_id
    python one_row.py TABLE "KEY, KEY"     if it takes two columns to name a row

The database is year.duckdb in this folder. The exit code is 1 if a key comes more than once, or is blank.
"""

import sys

import duckdb

DATABASE = "year.duckdb"
SHOWN = 5


def count(database, table: str, key: str) -> tuple[int, int, int]:
    """Return how many rows there are, how many different keys, and in how many rows a part of the key is blank."""
    blank = " OR ".join(f"{column.strip()} IS NULL" for column in key.split(","))
    return database.execute(f"""
        SELECT count(*), count(DISTINCT ({key})), count(*) FILTER ({blank})
        FROM {table}""").fetchone()


def repeats(database, table: str, key: str) -> list[tuple]:
    """Return the keys that come more than once, with how often. The most frequent comes first."""
    return database.execute(f"""
        SELECT {key}, count(*) AS rows FROM {table}
        GROUP BY {key} HAVING count(*) > 1
        ORDER BY rows DESC, {key}""").fetchall()


def main(table: str, key: str) -> int:
    """Print what was found, and return the exit code."""
    with duckdb.connect(DATABASE, read_only=True) as database:
        rows, different, blank = count(database, table, key)
        twice = repeats(database, table, key)
    print(f"{table}: {rows} rows, {different} different {key}")
    if blank:
        print(f"  {key} is blank in {blank} rows")
    for *name, many in twice[:SHOWN]:
        print(f"  {' '.join(map(str, name))} is there {many} times")
    if len(twice) > SHOWN:
        print(f"  and {len(twice) - SHOWN} more")
    if not twice and not blank:
        print(f"  one row is one {key}")
    return 1 if twice or blank else 0


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:]))
