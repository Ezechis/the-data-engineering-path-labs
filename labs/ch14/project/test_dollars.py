"""Every trade must be in the report once, whatever the rates are like. This needs no data."""

from decimal import Decimal
from pathlib import Path

import duckdb
import pytest

PROJECT = Path(__file__).resolve().parents[1]


@pytest.fixture
def report():
    """Run the report on two trades. The first day has two currencies, and the second has none."""
    tables = duckdb.connect()
    for name in ["clients.sql", "trades.sql", "rates.sql"]:
        tables.execute((PROJECT / "sql" / name).read_text(encoding="utf-8"))
    tables.execute("""
        INSERT INTO clients VALUES ('0004127', 'Adaeze Obi', 'Lagos', 2);
        INSERT INTO securities VALUES ('BETAOIL', 'Beta Oil Plc', NULL);
        INSERT INTO trades VALUES
            ('T-1', '2026-01-19', '0004127', 'BETAOIL', 'BUY', 100, 97.00),
            ('T-2', '2026-01-20', '0004127', 'BETAOIL', 'BUY', 200, 97.00);
        INSERT INTO fx_rate VALUES
            ('2026-01-19', 'US DOLLAR', 1454.50, 1455.00, 1455.50),
            ('2026-01-19', 'POUNDS STERLING', 1963.50, 1964.00, 1964.50);
    """)
    question = (PROJECT / "reports" / "trades_in_dollars.sql").read_text(encoding="utf-8")
    return tables.execute(question).fetchall()


def test_each_trade_is_there_once(report):
    assert [row[0] for row in report] == ["T-1", "T-2"]


def test_the_dollars_are_right_and_a_missing_rate_leaves_a_blank(report):
    assert [row[-1] for row in report] == [Decimal("6.67"), None]
