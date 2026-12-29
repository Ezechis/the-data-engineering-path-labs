"""Play the office's own system, up to a moment that you choose.

    python office.py until "2027-01-04 17:00"        makes office.duckdb as it was at that moment

saved.csv has one line for each time that somebody pressed the button "Save". Nobody can wait for the evening
in a lab, so this program takes the lines up to your moment, and leaves the rest for later.
"""

import sys
from datetime import datetime
from pathlib import Path

import duckdb

HERE = Path(__file__).resolve().parent
OFFICE = "office.duckdb"
SYSTEM = """
    CREATE TABLE clock AS SELECT $moment::TIMESTAMP AS now;
    CREATE TABLE trades (
        trade_id     VARCHAR        PRIMARY KEY,
        trade_date   DATE           NOT NULL,
        client_no    VARCHAR        NOT NULL,
        symbol       VARCHAR        NOT NULL,
        side         VARCHAR        NOT NULL,
        quantity     INTEGER        NOT NULL,
        price_ngn    DECIMAL(10,2)  NOT NULL,
        branch_code  VARCHAR,
        changed_at   TIMESTAMP      NOT NULL
    );
    INSERT INTO trades
    SELECT * EXCLUDE (saved_at, what, line)
    FROM (SELECT *, row_number() OVER () AS line FROM read_csv($saved, all_varchar = true))
    WHERE saved_at::TIMESTAMP <= $moment::TIMESTAMP
    QUALIFY row_number() OVER (PARTITION BY trade_id ORDER BY saved_at DESC, line DESC) = 1 AND what <> 'removed';
"""


def until(moment: datetime, place: str = OFFICE) -> int:
    """Make the office's database as it was at a moment. Return how many trades it has."""
    Path(place).unlink(missing_ok=True)
    values = {"moment": moment, "saved": (HERE / "data" / "saved.csv").as_posix()}
    with duckdb.connect(place) as office:
        for statement in SYSTEM.split(";")[:-1]:
            used = {name: value for name, value in values.items() if f"${name}" in statement}
            office.execute(statement, used)
        return office.execute("SELECT count(*) FROM trades").fetchone()[0]


if __name__ == "__main__":
    if len(sys.argv) != 3 or sys.argv[1] != "until":
        sys.exit(__doc__)
    when = datetime.fromisoformat(sys.argv[2])
    print(f"{when:%A %d %B, %H:%M}. The office has {until(when)} trades")
