"""The edge of a day in Lagos, the edge of a week, and names with something invisible in them."""

from datetime import date
from pathlib import Path

import duckdb
import pytest

PROJECT = Path(__file__).resolve().parents[1]


@pytest.fixture
def tables():
    """Return a database with the project's tables and views, one client and one company."""
    database = duckdb.connect()
    for name in ["clients.sql", "trades.sql", "orders.sql", "rates.sql", "published.sql", "views.sql"]:
        database.execute((PROJECT / "sql" / name).read_text(encoding="utf-8"))
    database.execute("""
        INSERT INTO clients VALUES ('0004127', 'Adaeze Obi', 'Lagos', 2);
        INSERT INTO securities VALUES ('BETAOIL', 'Beta Oil Plc', NULL)""")
    return database


@pytest.mark.parametrize("placed_at, day", [
    ("2026-01-31 22:59:59", date(2026, 1, 31)),
    ("2026-01-31 23:00:00", date(2026, 2, 1)),
])
def test_the_day_of_an_order_is_the_day_in_lagos(tables, placed_at, day):
    tables.execute("INSERT INTO orders (order_id, placed_at, client_no, symbol, side, quantity)"
                   " VALUES ('O-1', ?, '0004127', 'BETAOIL', 'BUY', 100)", [placed_at])
    assert tables.execute("SELECT day FROM orders_lagos").fetchall() == [(day,)]


def test_a_week_that_goes_over_new_year_is_one_week(tables):
    tables.execute("""INSERT INTO trades VALUES
        ('T-1', '2025-12-31', '0004127', 'BETAOIL', 'BUY', 100, 97.00),
        ('T-2', '2026-01-02', '0004127', 'BETAOIL', 'BUY', 100, 97.00)""")
    weeks = tables.execute("SELECT DISTINCT week_begins FROM trades_in_dollars").fetchall()
    assert weeks == [(date(2025, 12, 29),)]


def test_names_with_invisible_ends_and_old_names_are_one_currency(tables):
    tables.execute("""INSERT INTO published VALUES
        (1, '2012-08-06', 'EURO ', 192.0, 192.5, 193.0),
        (2, '2012-08-07', 'EURO' || chr(9), 192.6, 193.1, 193.6),
        (3, '2012-08-28', 'DANISH KRONER', 25.8, 25.9, 26.0),
        (4, '2012-08-29', 'DANISH KRONA', 25.8, 25.9, 26.0)""")
    names = tables.execute("SELECT currency, count(*) FROM rate_once GROUP BY currency ORDER BY currency").fetchall()
    assert names == [("DANISH KRONA", 2), ("EURO", 2)]
