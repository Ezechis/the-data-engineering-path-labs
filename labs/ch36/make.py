"""Make the tables in list.txt, one after the other, in the order of the list.

    python make.py                             everything in the list
    python make.py newest_trades sales_lines   only these, in this order
"""

import argparse
import sys
from pathlib import Path

import duckdb

parser = argparse.ArgumentParser()
parser.add_argument("tables", nargs="*")
parser.add_argument("--in", dest="place", default="store.duckdb", help="another store than store.duckdb")
options = parser.parse_args()

with duckdb.connect(options.place) as store:
    for name in options.tables or Path("list.txt").read_text(encoding="utf-8").split():
        query = Path(f"tables/{name}.sql").read_text(encoding="utf-8")
        try:
            store.execute(f"CREATE OR REPLACE TABLE {name} AS\n{query}")
        except duckdb.Error as problem:
            sys.exit(f"{name}: {str(problem).splitlines()[0]}")
        rows = store.execute(f"SELECT count(*) FROM {name}").fetchone()[0]
        print(f"{name:<14}{rows:>4} rows")
