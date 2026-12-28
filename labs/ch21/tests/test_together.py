"""A query is tested like a function: a few rows whose answer you know."""

import sys
from decimal import Decimal
from pathlib import Path

import duckdb
import pytest

LAB = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(LAB))
import search  # noqa: E402
import ten_tasks  # noqa: E402

REPORT = (LAB / "report.sql").read_text(encoding="utf-8")


@pytest.fixture
def small():
    """Return the brokerage's tables, with two trades and one rate in them."""
    database = duckdb.connect()
    database.execute((LAB / "tables.sql").read_text(encoding="utf-8"))
    database.execute("""
        INSERT INTO clients VALUES ('0004127', 'Adaeze Obi', 'Lagos', 2);
        INSERT INTO securities VALUES ('BETAOIL', 'Beta Oil Plc', NULL);
        INSERT INTO trades VALUES ('T-1', '2026-01-19', '0004127', 'BETAOIL', 'BUY', 100, 10.10),
                                  ('T-2', '2026-01-20', '0004127', 'BETAOIL', 'BUY', 100, 20.00);
        INSERT INTO fx_rate VALUES ('2026-01-19', 'US DOLLAR', 1449, 1450, 1451);
    """)
    return database


def test_half_a_kobo_goes_up_and_a_blank_is_not_a_zero(small):
    # 1,010.00 at 0.45 per cent is 4.545, and 2,000.00 is 9.00. Only one day has a rate.
    assert small.execute(REPORT).fetchone() == (2, Decimal("13.55"), 1450.0)


def test_no_trades_and_no_error(small):
    small.execute("DELETE FROM trades")
    assert small.execute(REPORT).fetchone() == (0, None, None)


@pytest.mark.parametrize("name", search.NAMES)
def test_a_parameter_never_harms_the_table(name):
    database = search.new_newsletter()
    search.with_a_parameter(database, name)
    assert database.execute("SELECT count(*) FROM newsletter").fetchone() == (3,)


@pytest.fixture(scope="module")
def brokerage():
    """Return the brokerage's database with all of January."""
    database = duckdb.connect()
    database.execute(f"SET file_search_path = '{LAB.as_posix()}'")
    for name in ("tables.sql", "load.sql"):
        database.execute((LAB / name).read_text(encoding="utf-8"))
    return database


@pytest.mark.parametrize("number", list(ten_tasks.SQL))
def test_both_ways_agree(brokerage, number):
    in_sql, in_python = ten_tasks.both_ways(brokerage, number)
    assert in_sql == in_python
