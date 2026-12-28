"""The edges of a day and of a month, and text that must not turn into a wrong value."""

from datetime import date
from decimal import Decimal
from pathlib import Path

import duckdb
import pytest

LAB = Path(__file__).resolve().parents[1]


def step(number: int) -> str:
    """Return the SQL of one step of questions.sql."""
    text = (LAB / "questions.sql").read_text(encoding="utf-8")
    return text.split(f"-- Step {number}: ")[1].split("\n", 1)[1].split("\n-- Step ")[0]


@pytest.fixture
def brokerage(monkeypatch):
    """Return a new database in memory, with the tables and the two views."""
    monkeypatch.chdir(LAB)
    database = duckdb.connect()
    for name in ["tables.sql", "load.sql", "more_tables.sql"]:
        database.execute(Path(name).read_text(encoding="utf-8"))
    database.execute(step(17))
    database.execute(step(21))
    return database


@pytest.mark.parametrize("placed_at, month", [
    ("2026-01-31 22:59:59.999", date(2026, 1, 1)),
    ("2026-01-31 23:00:00", date(2026, 2, 1)),
    ("2025-12-31 23:00:00", date(2026, 1, 1)),
])
def test_the_month_changes_at_midnight_in_lagos(brokerage, placed_at, month):
    brokerage.execute("INSERT INTO orders (order_id, placed_at, client_no, symbol, side, quantity)"
                      " VALUES ('O-1', ?, '0004127', 'BETAOIL', 'BUY', 100)", [placed_at])
    assert brokerage.execute("SELECT month FROM orders_lagos WHERE order_id = 'O-1'").fetchone() == (month,)


def test_every_order_is_in_one_month(brokerage):
    assert brokerage.execute("SELECT count(*) FROM orders_lagos").fetchone() == (14,)
    assert brokerage.execute(step(10)).fetchone() == (12,)


def test_the_sheet_is_read_with_the_day_first(brokerage):
    row = brokerage.execute("SELECT day, symbol, quantity, price FROM sheet_read WHERE line = 3").fetchone()
    assert row == (date(2025, 1, 31), "CHIBANK", 2000, Decimal("61.25"))


def test_a_day_that_does_not_exist_is_blank_and_not_another_day(brokerage):
    assert brokerage.execute("SELECT day FROM sheet_read WHERE line = 5").fetchone() == (None,)
