"""January's report again. SQL does the sums, and Python asks and prints."""

from pathlib import Path

import duckdb

question = Path("report.sql").read_text(encoding="utf-8")
with duckdb.connect("brokerage.duckdb", read_only=True) as database:
    trades, earned, average_rate = database.execute(question).fetchone()

print("trades:      ", trades)
print("earned:      ", earned)
print("average rate:", average_rate)
