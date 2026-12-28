"""An index changes how a question is answered, and never what the answer is. And no payment is lost."""

import re
import sys
from pathlib import Path

import duckdb
import pytest

LAB = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(LAB))
import two_tellers  # noqa: E402

ONE_CLIENT = "SELECT sum(quantity) FROM trades WHERE client_no = '0004127'"
ONE_DAY = "SELECT sum(quantity) FROM trades WHERE trade_date = DATE '2023-05-05'"


@pytest.fixture(scope="module")
def big():
    """Return a database in memory with the two million trades."""
    database = duckdb.connect()
    database.execute((LAB / "big.sql").read_text(encoding="utf-8"))
    return database


def how(database, question):
    """Return the kind of scan, and how many blocks were read."""
    plan = database.execute("EXPLAIN ANALYZE " + question).fetchall()[0][1]
    kind = re.search(r"Type: (\w+)", plan)[1]
    return kind, int(re.search(r"Row Groups Scanned: (\d+)", plan)[1])


def test_an_index_changes_the_way_and_not_the_answer(big):
    before = big.execute(ONE_CLIENT).fetchone()
    assert how(big, ONE_CLIENT) == ("Sequential", 17)
    big.execute("CREATE INDEX trades_by_client ON trades (client_no)")
    assert how(big, ONE_CLIENT) == ("Index", 0)
    assert big.execute(ONE_CLIENT).fetchone() == before


def test_rows_in_the_order_of_the_day_need_no_index_for_one_day(big):
    assert how(big, ONE_DAY) == ("Sequential", 1)


def test_read_then_write_loses_a_payment():
    assert two_tellers.read_then_write() == 50000


@pytest.mark.parametrize("way", [two_tellers.database_does_the_sum, two_tellers.in_transactions, two_tellers.only_if_unchanged])
def test_the_other_ways_lose_nothing(way):
    assert way() == 20000
