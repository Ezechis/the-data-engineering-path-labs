"""What was the best day of a branch? This program puts its question together only when it runs."""

import duckdb

WHAT, WHERE = "turn" + "over", "branch" + "_days"

with duckdb.connect("firm.duckdb", read_only=True) as database:
    print(database.execute(f"SELECT max({WHAT}) FROM {WHERE}").fetchone()[0])
