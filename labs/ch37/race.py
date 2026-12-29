"""One question to one file, in four ways: how many lines are there for each day, each share, and each thing that happened?

    python race.py orders.csv             are the four answers the same?
    python race.py orders.csv --time      and how long did each one take, and how much memory?

Each way runs in a program of its own, so that none of them gets a warm start from another. With --time, all four are
started five times, and the best time counts: whatever else a computer is doing can only make a program slower.
"""

import json
import subprocess
import sys
import time
from collections import Counter

import room


def with_a_belt(path: str) -> list:
    """Plain Python, one line at a time."""
    from belt import rows
    counted = Counter((line["moment"][:10], line["symbol"], line["what"]) for line in rows(path))
    return [[*key, count] for key, count in counted.items()]


def with_pandas(path: str) -> list:
    """The whole table in memory, and only the three columns."""
    import pandas as pd
    lines = pd.read_csv(path, usecols=["moment", "symbol", "what"])
    lines["day"] = lines["moment"].str[:10]
    return [[*key, int(count)] for key, count in lines.groupby(["day", "symbol", "what"]).size().items()]


def with_polars(path: str) -> list:
    """A plan first, and then the work, on every core."""
    import polars as pl
    lines = pl.scan_csv(path, infer_schema=False)
    plan = lines.group_by(pl.col("moment").str.slice(0, 10), "symbol", "what").agg(pl.len())
    return [list(row) for row in plan.collect(engine="streaming").iter_rows()]


def with_duckdb(path: str) -> list:
    """The same question in SQL."""
    import duckdb
    question = "SELECT moment[:10], symbol, what, count(*) FROM read_csv($1, all_varchar = true, quote = '\"') GROUP BY ALL"
    return [list(row) for row in duckdb.execute(question, [path]).fetchall()]


WAYS = {"belt": with_a_belt, "pandas": with_pandas, "Polars": with_polars, "DuckDB": with_duckdb}


def main(path: str, clock: bool) -> int:
    """Start each way, and lay the answers beside each other."""
    answers, held, seconds = {}, {}, dict.fromkeys(WAYS, float("inf"))
    for _ in range(5 if clock else 1):
        for way in WAYS:
            begun = time.perf_counter()
            said = subprocess.run([sys.executable, __file__, path, "--only", way], capture_output=True, check=True)
            seconds[way] = min(seconds[way], time.perf_counter() - begun)
            answers[way], held[way] = json.loads(said.stdout)
    for way, answer in answers.items():
        measured = f", {seconds[way]:5.1f} seconds, {held[way]:>5,} MB" if clock else ""
        print(f"{way:<7} {len(answer)} groups, {sum(row[-1] for row in answer):,} lines{measured}")
    same = all(answer == answers["belt"] for answer in answers.values())
    print("all four say the same" if same else "THEY DO NOT AGREE")
    return 0 if same else 1


if __name__ == "__main__":
    if sys.argv[2:3] == ["--only"]:
        print(json.dumps([sorted(WAYS[sys.argv[3]](sys.argv[1])), room.held() // room.MB]))
    elif len(sys.argv) > 1:
        sys.exit(main(sys.argv[1], "--time" in sys.argv))
    else:
        sys.exit(__doc__)
