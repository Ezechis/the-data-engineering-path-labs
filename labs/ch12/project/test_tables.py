"""Do the project's tables keep their rules? This needs no data, so it runs on any computer."""

from pathlib import Path

import duckdb
import pytest

SQL = Path(__file__).resolve().parents[1] / "sql"
ADAEZE = "INSERT INTO clients VALUES ('0004127', 'Adaeze Obi', 'Lagos', 2)"
TRADE = "INSERT INTO trades VALUES ('T-1', '2026-01-12', '0004127', 'BETAOIL', 'BUY', 100, 97.10)"
RATE = "INSERT INTO fx_rate VALUES ('2026-01-12', 'US DOLLAR', 1.0, 2.0, 3.0)"


def empty_tables():
    """Return a new database in memory, with the project's tables and no rows."""
    database = duckdb.connect()
    for name in ["clients.sql", "trades.sql", "rates.sql"]:
        database.execute((SQL / name).read_text(encoding="utf-8"))
    return database


@pytest.mark.parametrize("row", [ADAEZE, RATE])
def test_the_same_row_twice_is_refused(row):
    database = empty_tables()
    database.execute(row)
    with pytest.raises(duckdb.ConstraintException, match="Duplicate key"):
        database.execute(row)


def test_a_trade_needs_a_client():
    database = empty_tables()
    database.execute("INSERT INTO securities VALUES ('BETAOIL', 'Beta Oil Plc', NULL)")
    with pytest.raises(duckdb.ConstraintException, match="foreign key"):
        database.execute(TRADE)
    database.execute(ADAEZE)
    database.execute(TRADE)
