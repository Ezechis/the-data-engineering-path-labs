"""Put one of the office's answers into the table of trades. A trade that is there already is replaced.

    python put_in.py upsert.sql answers/2027-01-12.csv
    python put_in.py careful.sql answers/2027-01-12.csv          what is newer stays
"""

import sys
from pathlib import Path

import duckdb

TABLE = """
    CREATE TABLE IF NOT EXISTS trades (
        trade_id     VARCHAR        PRIMARY KEY,
        trade_date   DATE           NOT NULL,
        client_no    VARCHAR        NOT NULL,
        symbol       VARCHAR        NOT NULL,
        side         VARCHAR        NOT NULL,
        quantity     INTEGER        NOT NULL,
        price_ngn    DECIMAL(10,2)  NOT NULL,
        branch_code  VARCHAR,
        changed_at   TIMESTAMP      NOT NULL
    )"""


def put_in(trades, statement: str, answer: str) -> int:
    """Put one answer in. Return how many trades the table has."""
    trades.execute(TABLE)
    trades.execute(Path(statement).read_text(encoding="utf-8"), {"answer": answer})
    return trades.execute("SELECT count(*) FROM trades").fetchone()[0]


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    with duckdb.connect("trades.duckdb") as database:
        print(f"{sys.argv[2]} is in. The table has {put_in(database, sys.argv[1], sys.argv[2])} trades")
