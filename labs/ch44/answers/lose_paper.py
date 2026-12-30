"""Somebody tidies files/ by hand, and throws away the oldest paper. Who notices?"""

import sys
from pathlib import Path

import duckdb

sys.path.insert(0, str(Path(__file__).parent.parent))
from lake import month_ends, open_lake  # noqa: E402

oldest = min(file for file in Path("files/main/trades").glob("*.parquet") if not file.stem.endswith("delete"))
oldest.unlink()
con = open_lake()
for name, version in {"today": None, **month_ends(con)}.items():
    then = "" if version is None else f"AT (VERSION => {version})"
    try:
        print(f"  {name:<8}{con.execute(f'SELECT count(DISTINCT trade) FROM trades {then}').fetchone()[0]:>6} trades")
    except duckdb.IOException:
        print(f"  {name:<8}CANNOT BE READ: a paper is missing")
