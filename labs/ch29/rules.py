"""A rule stands in the book, and nobody checks it.

A trade has one number, and each number is there once. So it says on the page. Then a file is brought a second time.
"""

import json
from pathlib import Path

import duckdb
from stock_book import Table
from visitor import Visitor

HERE = Path("work/promised")
RULE = {"trade_no": "each number once"}


def bring(table: Table, name: str, question: str) -> None:
    file = HERE / name
    duckdb.sql(f"COPY ({question}) TO '{file.as_posix()}'")
    table.depot.put(f"promised/data/{name}", file.read_bytes())
    table.change([f"promised/data/{name}"], [], f"{name} came")
    print(f"{name}: taken in, page {table.newest()}")


if __name__ == "__main__":
    HERE.mkdir(exist_ok=True)
    table = Table(Visitor("naija"), "promised")
    table.depot.put("promised/rules.json", json.dumps(RULE).encode())
    print("the rule:", table.depot.get("promised/rules.json").decode())
    bring(table, "monday.parquet", "SELECT trade_no, quantity FROM 'work/days/2026-03.parquet' WHERE trade_no BETWEEN 149001 AND 149100")
    bring(table, "tuesday.parquet", "SELECT trade_no, quantity FROM 'work/days/2026-03.parquet' WHERE trade_no BETWEEN 149091 AND 149200")
    print(duckdb.sql(f"SELECT count(*) AS trades, count(DISTINCT trade_no) AS different, sum(quantity) AS shares FROM '{HERE.as_posix()}/*.parquet'"))
    print(duckdb.sql(f"SELECT trade_no, count(*) AS times FROM '{HERE.as_posix()}/*.parquet' GROUP BY trade_no HAVING count(*) > 1 ORDER BY trade_no LIMIT 3"))
