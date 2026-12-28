"""The report of a month: only its own days, and a blank is never a zero."""

import sys
from datetime import date
from decimal import Decimal
from pathlib import Path

import duckdb
import pytest

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT / "src"))
import month_report  # noqa: E402

JANUARY = date(2026, 1, 1)


@pytest.fixture
def three_trades():
    """Return the project's tables with trades on 19 and 20 January and on 2 February, and one rate."""
    database = duckdb.connect()
    for name in ["clients.sql", "trades.sql", "orders.sql", "rates.sql", "published.sql", "views.sql"]:
        database.execute((PROJECT / "sql" / name).read_text(encoding="utf-8"))
    database.execute("""
        INSERT INTO clients VALUES ('0004127', 'Adaeze Obi', 'Lagos', 2);
        INSERT INTO securities VALUES ('BETAOIL', 'Beta Oil Plc', NULL);
        INSERT INTO trades VALUES ('T-1', '2026-01-19', '0004127', 'BETAOIL', 'BUY', 100, 14.50),
                                  ('T-2', '2026-01-20', '0004127', 'BETAOIL', 'BUY', 100, 20.00),
                                  ('T-3', '2026-02-02', '0004127', 'BETAOIL', 'BUY', 100, 30.00);
        INSERT INTO fx_rate VALUES ('2026-01-19', 'US DOLLAR', 1449, 1450, 1451);
    """)
    return database


def test_only_the_days_of_the_month(three_trades):
    assert month_report.days_of(three_trades, JANUARY) == [
        (date(2026, 1, 19), 1, Decimal("1450.00"), Decimal("1.00"), 0),
        (date(2026, 1, 20), 1, Decimal("2000.00"), None, 1),
    ]


def test_the_page_says_that_a_rate_is_missing(three_trades):
    page = month_report.as_text(JANUARY, month_report.days_of(three_trades, JANUARY))
    assert "| 20 Jan | 1 | 2,000.00 | no rate |" in page
    assert page.endswith("not in the dollars: 1\n")


@pytest.mark.parametrize("text", ["2026-13", "January", "", "2026-01'; DROP TABLE trades; --"])
def test_what_is_not_a_month_never_reaches_the_database(text):
    with pytest.raises(ValueError):
        month_report.first_day(text)
