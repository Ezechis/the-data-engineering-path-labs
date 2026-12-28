"""Load the lists of clients into a small vault, one after another. Nothing in it is ever changed or taken away.

    python vault.py        and once more, to see that nothing comes in twice

It has a database of its own, vault.duckdb.
"""

import sys
from pathlib import Path

import duckdb

DATABASE = "vault.duckdb"
LISTS = Path("data/clients")
TABLES = """
    CREATE TABLE IF NOT EXISTS hub_client (
        client_hk VARCHAR PRIMARY KEY, client_no VARCHAR NOT NULL, first_seen DATE NOT NULL, source VARCHAR NOT NULL);
    CREATE TABLE IF NOT EXISTS sat_client (
        client_hk VARCHAR NOT NULL, seen_on DATE NOT NULL, fingerprint VARCHAR NOT NULL,
        name VARCHAR, city VARCHAR, risk_profile VARCHAR, PRIMARY KEY (client_hk, seen_on))"""
COMES = """
    CREATE OR REPLACE TEMP TABLE comes AS
    SELECT md5(client_no) AS client_hk, client_no, CAST(? AS DATE) AS seen_on,
           md5(concat_ws('|', name, city, risk_profile)) AS fingerprint, name, city, risk_profile
    FROM read_csv(?, all_varchar = true)"""
HUB = """
    INSERT INTO hub_client
    SELECT client_hk, client_no, seen_on, 'front office' FROM comes
    WHERE client_hk NOT IN (SELECT client_hk FROM hub_client)"""
SATELLITE = """
    INSERT INTO sat_client
    SELECT c.client_hk, c.seen_on, c.fingerprint, c.name, c.city, c.risk_profile FROM comes AS c
    WHERE c.fingerprint IS DISTINCT FROM (
        SELECT max_by(s.fingerprint, s.seen_on) FROM sat_client AS s
        WHERE s.client_hk = c.client_hk AND s.seen_on <= c.seen_on)"""


def load(database, file: Path) -> tuple[int, int]:
    """Load one list. Return how many clients are new, and for how many something else is new."""
    database.execute("BEGIN")
    database.execute(COMES, [file.stem, str(file)])
    clients = database.execute(HUB).fetchone()[0]
    details = database.execute(SATELLITE).fetchone()[0]
    database.execute("COMMIT")
    return clients, details


def main() -> int:
    """Load every list, the oldest first."""
    with duckdb.connect(DATABASE) as database:
        database.execute(TABLES)
        for file in sorted(LISTS.glob("*.csv")):
            clients, details = load(database, file)
            print(f"{file.stem}: {clients:>2} new in the hub, {details:>2} new in the satellite")
    return 0


if __name__ == "__main__":
    sys.exit(main())
