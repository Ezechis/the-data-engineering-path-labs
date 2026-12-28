"""Changes that belong together, and loads that can be run twice."""

import sys
from decimal import Decimal
from pathlib import Path

import duckdb
import pytest

LAB = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(LAB))

from power_cut import after_the_cut  # noqa: E402


def step(number: int) -> str:
    """Return the SQL of one step of questions.sql."""
    text = (LAB / "questions.sql").read_text(encoding="utf-8")
    return text.split(f"-- Step {number}: ")[1].split("\n", 1)[1].split("\n-- Step ")[0]


@pytest.fixture
def brokerage(monkeypatch):
    """Return a new database in memory, with all the tables."""
    monkeypatch.chdir(LAB)
    database = duckdb.connect()
    for name in ["tables.sql", "load.sql", "more_tables.sql"]:
        database.execute(Path(name).read_text(encoding="utf-8"))
    return database


@pytest.mark.parametrize("case, shares, money", [
    ("in a transaction, cut after the first change", 600, "150000.00"),
    ("in a transaction, cut before COMMIT", 600, "150000.00"),
    ("in a transaction, cut after COMMIT", 100, "199000.00"),
])
def test_a_sale_happens_whole_or_not_at_all(monkeypatch, case, shares, money):
    monkeypatch.chdir(LAB)
    assert after_the_cut(case) == (shares, Decimal(money))


def test_nobody_can_sell_more_than_there_is(brokerage):
    with pytest.raises(duckdb.ConstraintException):
        brokerage.execute("UPDATE holdings SET quantity = quantity - 5000 WHERE symbol = 'BETAOIL'")


def test_loading_the_rates_twice_is_the_same_as_once(brokerage):
    everything = "SELECT * FROM fx_rate ORDER BY rate_date, currency"
    brokerage.execute(step(16))
    once = brokerage.execute(everything).fetchall()
    brokerage.execute(step(16))
    assert brokerage.execute(everything).fetchall() == once
    assert len(once) == 41


def test_loading_a_day_again_leaves_the_other_days_alone(brokerage):
    others = "SELECT * FROM trades WHERE trade_date <> '2026-01-26' ORDER BY trade_id"
    before = brokerage.execute(others).fetchall()
    for _ in range(2):
        brokerage.execute(step(18))
    assert brokerage.execute(others).fetchall() == before
    day = brokerage.execute("SELECT trade_id FROM trades WHERE trade_date = '2026-01-26' ORDER BY ALL").fetchall()
    assert day == [("T-1017",), ("T-1025",)]
