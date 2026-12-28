"""Which blanks may an order have? This needs no data."""

from pathlib import Path

import duckdb
import pytest

SQL = Path(__file__).resolve().parents[1] / "sql"
ORDER = "INSERT INTO orders VALUES ('O-1', '2026-01-26 08:12', '0004127', 'BETAOIL', 'BUY', {}, {}, NULL, NULL)"


@pytest.fixture
def database():
    """Return a new database in memory, with one client and one company."""
    tables = duckdb.connect()
    for name in ["clients.sql", "trades.sql", "orders.sql"]:
        tables.execute((SQL / name).read_text(encoding="utf-8"))
    tables.execute("INSERT INTO clients VALUES ('0004127', 'Adaeze Obi', 'Lagos', 2)")
    tables.execute("INSERT INTO securities VALUES ('BETAOIL', 'Beta Oil Plc', NULL)")
    return tables


def test_an_order_may_have_no_limit(database):
    database.execute(ORDER.format(100, "NULL"))


@pytest.mark.parametrize("quantity, limit", [("NULL", 97), (100, 0)])
def test_these_orders_are_refused(database, quantity, limit):
    with pytest.raises(duckdb.ConstraintException):
        database.execute(ORDER.format(quantity, limit))
