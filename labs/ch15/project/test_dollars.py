"""The two reports in dollars, on two trades. The first day has two currencies, and the second has none."""

from decimal import Decimal
from pathlib import Path

import duckdb
import pytest

PROJECT = Path(__file__).resolve().parents[1]


@pytest.fixture
def ask():
    """Return a function that runs one report and gives back its rows."""
    tables = duckdb.connect()
    for name in ["clients.sql", "trades.sql", "rates.sql"]:
        tables.execute((PROJECT / "sql" / name).read_text(encoding="utf-8"))
    tables.execute("""
        INSERT INTO clients VALUES ('0004127', 'Adaeze Obi', 'Lagos', 2);
        INSERT INTO securities VALUES ('BETAOIL', 'Beta Oil Plc', NULL);
        INSERT INTO trades VALUES
            ('T-1', '2026-01-19', '0004127', 'BETAOIL', 'BUY', 100, 97.00),
            ('T-2', '2026-01-19', '0004127', 'BETAOIL', 'BUY', 100, 97.00),
            ('T-3', '2026-01-20', '0004127', 'BETAOIL', 'BUY', 200, 97.00);
        INSERT INTO fx_rate VALUES
            ('2026-01-19', 'US DOLLAR', 1454.50, 1455.00, 1455.50),
            ('2026-01-19', 'POUNDS STERLING', 1963.50, 1964.00, 1964.50);
    """)
    return lambda name: tables.execute((PROJECT / "reports" / name).read_text(encoding="utf-8")).fetchall()


def test_each_trade_is_there_once(ask):
    assert [row[0] for row in ask("trades_in_dollars.sql")] == ["T-1", "T-2", "T-3"]


def test_a_missing_rate_leaves_a_blank(ask):
    assert [row[-1] for row in ask("trades_in_dollars.sql")] == [Decimal("6.67"), Decimal("6.67"), None]


def test_each_day_is_there_once_and_says_what_is_missing(ask):
    days = [(str(day), trades, naira, dollars, without)
            for day, trades, naira, dollars, without in ask("dollars_by_day.sql")]
    assert days == [
        ("2026-01-19", 2, Decimal("19400.00"), Decimal("13.33"), 0),
        ("2026-01-20", 1, Decimal("19400.00"), None, 1),
    ]
