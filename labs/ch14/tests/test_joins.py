"""Which joins keep every trade, and which clients are left over?"""

import sys
from pathlib import Path

import duckdb
import pytest

LAB = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(LAB))
from check_join import JOINS, keeps_every_trade  # noqa: E402


@pytest.fixture
def brokerage():
    """Return a new database in memory, with the tables made and filled."""
    database = duckdb.connect()
    for name in ["tables.sql", "load.sql", "exchange.sql"]:
        database.execute((LAB / name).read_text(encoding="utf-8"))
    return database


@pytest.mark.parametrize("name, expected", [
    ("to an e-mail address", False),
    ("to a rate, by the day", False),
    ("to a rate, by day and currency", True),
])
def test_does_the_join_keep_every_trade(brokerage, name, expected):
    assert keeps_every_trade(brokerage, JOINS[name]) is expected


def test_two_trades_have_no_rate_and_are_still_there(brokerage):
    join = JOINS["to a rate, by day and currency"]
    question = f"SELECT t.trade_id FROM trades AS t {join} WHERE r.central IS NULL ORDER BY t.trade_id"
    assert brokerage.execute(question).fetchall() == [("T-1009",), ("T-1010",)]


def test_two_ways_to_ask_who_has_not_traded(brokerage):
    left_join = """
        SELECT c.client_no FROM clients AS c
        LEFT JOIN trades AS t ON t.client_no = c.client_no
        WHERE t.trade_id IS NULL ORDER BY c.client_no"""
    not_exists = """
        SELECT c.client_no FROM clients AS c
        WHERE NOT EXISTS (SELECT 1 FROM trades AS t WHERE t.client_no = c.client_no)
        ORDER BY c.client_no"""
    expected = [("0046190",), ("0060214",), ("0087201",)]
    assert brokerage.execute(left_join).fetchall() == brokerage.execute(not_exists).fetchall() == expected


def test_not_in_finds_nothing_when_the_list_has_a_blank(brokerage):
    question = "SELECT count(*) FROM trades WHERE trade_id NOT IN (SELECT our_ref FROM their_trades)"
    assert brokerage.execute(question).fetchone() == (0,)
