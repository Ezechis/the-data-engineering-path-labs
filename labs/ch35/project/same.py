"""Lay two databases side by side, table by table, and say whether they hold the same rows.

    python src/same.py work/by_night.duckdb work/markets.duckdb
"""

import sys

import duckdb

TABLES = """
    SELECT table_name FROM duckdb_tables() WHERE database_name = $name ORDER BY table_name"""


def differences(first: str, second: str) -> dict[str, int]:
    """Return for each table how many rows are in one and not in the other."""
    found = {}
    with duckdb.connect() as both:
        both.execute(f"ATTACH '{first}' AS a (READ_ONLY); ATTACH '{second}' AS b (READ_ONLY)")
        here, there = ([table for table, in both.execute(TABLES, {"name": name}).fetchall()] for name in "ab")
        if here != there:
            raise ValueError(f"these tables are only in one of them: {', '.join(sorted(set(here) ^ set(there)))}")
        for table in here:
            found[table] = both.execute(f"""
                SELECT count(*) FROM ((FROM a.{table} EXCEPT ALL FROM b.{table})
                                      UNION ALL (FROM b.{table} EXCEPT ALL FROM a.{table}))""").fetchone()[0]
    return found


def main(first: str, second: str) -> int:
    """Print what is not the same. The exit code is 1 if there is anything."""
    found = differences(first, second)
    for table, rows in found.items():
        if rows:
            print(f"{table}: {rows} rows are in one and not in the other")
    if not any(found.values()):
        print(f"{len(found)} tables, and every row is the same")
    return 1 if any(found.values()) else 0


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:]) if len(sys.argv) == 3 else __doc__)
