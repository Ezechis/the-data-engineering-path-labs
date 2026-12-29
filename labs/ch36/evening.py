"""Put the office's answer of one evening into the store.

    python evening.py 2027-01-18

An answer that is in already is not put in a second time. Nothing is changed in it, and nothing is left out:
whatever the office said stays here as it came, and all the tables are made from it.
"""

import argparse
from datetime import date
from pathlib import Path

import duckdb

STORE = "store.duckdb"
HERE = Path(__file__).resolve().parent.as_posix()
BEGIN = """
    CREATE TABLE IF NOT EXISTS answers (
        answered_on  DATE           NOT NULL,
        trade_id     VARCHAR        NOT NULL,
        trade_date   DATE           NOT NULL,
        client_no    VARCHAR        NOT NULL,
        symbol       VARCHAR        NOT NULL,
        side         VARCHAR        NOT NULL,
        quantity     INTEGER        NOT NULL,
        price_ngn    DECIMAL(10,2)  NOT NULL,
        branch_code  VARCHAR,
        changed_at   TIMESTAMP      NOT NULL
    );
    CREATE TABLE IF NOT EXISTS branches AS FROM read_csv('{here}/data/branches.csv', all_varchar = true);
    CREATE TABLE IF NOT EXISTS securities AS FROM read_csv('{here}/data/securities.csv', all_varchar = true)""".replace("{here}", HERE)


def put_in(store, evening: date) -> int:
    """Put one answer in, if it is not there yet. Return how many rows it has."""
    there = store.execute("SELECT count(*) FROM answers WHERE answered_on = $1", [evening]).fetchone()[0]
    if there:
        return 0
    store.execute("INSERT INTO answers SELECT $evening, * FROM read_csv($file, all_varchar = true)",
                  {"evening": evening, "file": f"{HERE}/answers/{evening}.csv"})
    return store.execute("SELECT count(*) FROM answers WHERE answered_on = $1", [evening]).fetchone()[0]


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("evening", type=date.fromisoformat, nargs="+", help="such as 2027-01-18")
    parser.add_argument("--in", dest="place", default=STORE, help="another store than store.duckdb")
    options = parser.parse_args()
    with duckdb.connect(options.place) as database:
        database.execute(BEGIN)
        for day in options.evening:
            print(f"{day:%A %d %B}: {put_in(database, day)} rows of the office are new in the store")
