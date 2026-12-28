"""Do the groups make the whole, and does the answer in dollars say what it left out?"""

import sys
from decimal import Decimal
from pathlib import Path

import duckdb
import pytest

LAB = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(LAB))
from every_trade import wrong_trades  # noqa: E402
from parts import total_of_parts, whole  # noqa: E402

RATED = "trades AS t LEFT JOIN fx_rate AS r ON r.rate_date = t.trade_date AND r.currency = 'US DOLLAR'"


@pytest.fixture
def brokerage():
    """Return a new database in memory, with the tables made and filled."""
    database = duckdb.connect()
    for name in ["tables.sql", "load.sql"]:
        database.execute((LAB / name).read_text(encoding="utf-8"))
    return database


@pytest.mark.parametrize("column", ["trade_date", "client_no", "symbol", "side"])
def test_the_parts_make_the_whole(brokerage, column):
    assert total_of_parts(brokerage, column) == whole(brokerage) == Decimal("4294305.00")


def test_a_lost_trade_and_a_doubled_one_are_found_although_the_total_is_right():
    two = duckdb.connect()
    two.execute("CREATE TABLE trades AS SELECT * FROM (VALUES ('A', 500), ('B', 500)) AS t(trade_id, naira)")
    report = "SELECT * FROM (VALUES ('A', 500), ('A', 500)) AS r(trade_id, naira)"
    assert two.execute(f"SELECT sum(naira) FROM ({report})").fetchone() == two.execute("SELECT sum(naira) FROM trades").fetchone()
    assert wrong_trades(two, report) == [("missing", "B"), ("more than once", "A")]


def test_the_price_of_one_share_gives_the_money_back(brokerage):
    paid, shares = brokerage.execute(
        "SELECT sum(quantity * price_ngn), sum(quantity) FROM trades"
        " WHERE symbol = 'DELTAFOODS' AND side = 'BUY'").fetchone()
    assert round(paid / shares * shares, 2) == paid == Decimal("841075.00")
    assert Decimal("12.70") * shares != paid


def test_one_day_has_no_dollars(brokerage):
    question = f"""
        SELECT t.trade_date::VARCHAR FROM {RATED}
        GROUP BY t.trade_date
        HAVING count(r.central) < count(*)"""
    assert brokerage.execute(question).fetchall() == [("2026-01-20",)]
