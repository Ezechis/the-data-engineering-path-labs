"""One line for each company, no repeats that disagree, and an average that says what is in it."""

import sys
from decimal import Decimal
from pathlib import Path

import duckdb
import pytest

LAB = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(LAB))
from five import last_five  # noqa: E402


def step(number: int) -> str:
    """Return the SQL of one step of questions.sql."""
    text = (LAB / "questions.sql").read_text(encoding="utf-8")
    return text.split(f"-- Step {number}: ")[1].split("\n", 1)[1].split("\n-- Step ")[0]


@pytest.fixture
def brokerage(monkeypatch):
    """Return a new database in memory, with the tables and the views."""
    monkeypatch.chdir(LAB)
    database = duckdb.connect()
    for name in ["tables.sql", "load.sql", "published.sql"]:
        database.execute(Path(name).read_text(encoding="utf-8"))
    database.execute(step(9))
    database.execute(step(19))
    return database


def test_the_newest_trade_of_each_company_is_one_line(brokerage):
    newest = brokerage.execute(step(14)).fetchall()
    assert [row[0] for row in newest] == ["ALPHACEM", "BETAOIL", "CHIBANK", "DELTAFOODS"]


def test_no_day_and_currency_is_there_twice(brokerage):
    twice = "SELECT rate_date, currency FROM rate_once GROUP BY ALL HAVING count(*) > 1"
    assert brokerage.execute(twice).fetchall() == []


def test_a_repeat_that_agrees_is_kept_once(brokerage):
    question = "SELECT central FROM rate_once WHERE rate_date = '2026-04-14' AND currency = 'SWISS FRANC'"
    assert brokerage.execute(question).fetchall() == [(Decimal("1720.8119"),)]


def test_two_rates_that_disagree_are_both_left_out(brokerage):
    question = "SELECT central FROM rate_once WHERE rate_date = '2026-05-25' AND currency = 'EURO'"
    assert brokerage.execute(question).fetchall() == []


def test_the_average_of_the_last_five_is_the_same_by_hand():
    assert last_five([10, 20, 30, 40, 50, 60]) == [10, 15, 20, 25, 30, 40]


def test_the_26th_is_compared_with_four_days_because_one_had_no_dollars(brokerage):
    days = {str(row[0]): row[1:] for row in brokerage.execute(step(24)).fetchall()}
    assert days["2026-01-26"] == (Decimal("540.00"), Decimal("203.43"), 4)
