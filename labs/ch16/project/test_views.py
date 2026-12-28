"""The views, on a handful of rates and trades. This needs no data."""

from decimal import Decimal
from pathlib import Path

import duckdb
import pytest

PROJECT = Path(__file__).resolve().parents[1]


@pytest.fixture
def tables():
    """Return a database with the project's tables and views, and nothing in them."""
    database = duckdb.connect()
    for name in ["clients.sql", "trades.sql", "rates.sql", "published.sql", "views.sql"]:
        database.execute((PROJECT / "sql" / name).read_text(encoding="utf-8"))
    return database


def test_a_repeat_that_agrees_is_there_once_and_one_that_does_not_is_left_out(tables):
    tables.execute("""
        INSERT INTO published VALUES
            (1, '2026-04-13', 'EURO', 1586.5, 1587.0, 1587.5),
            (2, '2026-04-14', 'EURO', 1584.3, 1584.9, 1585.5),
            (3, '2026-04-14', 'EURO', 1584.3, 1584.9, 1585.5),
            (4, '2026-05-25', 'EURO', 1599.5, 1600.1, 1600.7),
            (5, '2026-05-25', 'EURO', 1753.8, 1754.4, 1755.1)""")
    days = tables.execute("SELECT rate_date::VARCHAR FROM rate_once ORDER BY rate_date").fetchall()
    assert days == [("2026-04-13",), ("2026-04-14",)]


def test_a_day_is_not_part_of_its_own_average(tables):
    tables.execute("""
        INSERT INTO clients VALUES ('0004127', 'Adaeze Obi', 'Lagos', 2);
        INSERT INTO securities VALUES ('BETAOIL', 'Beta Oil Plc', NULL);
        INSERT INTO trades VALUES
            ('T-1', '2026-01-19', '0004127', 'BETAOIL', 'BUY', 100, 100.00),
            ('T-2', '2026-01-20', '0004127', 'BETAOIL', 'BUY', 100, 100.00),
            ('T-3', '2026-01-21', '0004127', 'BETAOIL', 'BUY', 500, 100.00);
        INSERT INTO fx_rate VALUES
            ('2026-01-19', 'US DOLLAR', 999, 1000, 1001),
            ('2026-01-21', 'US DOLLAR', 999, 1000, 1001)""")
    report = (PROJECT / "reports" / "days_compared.sql").read_text(encoding="utf-8")
    rows = [(str(day), *rest) for day, *rest in tables.execute(report).fetchall()]
    assert rows == [
        ("2026-01-19", Decimal("10.00"), None, 0),
        ("2026-01-20", None, Decimal("10.00"), 1),
        ("2026-01-21", Decimal("50.00"), Decimal("10.00"), 1),
    ]
