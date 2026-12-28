"""Does every order appear somewhere, and exactly once?"""

import sys
from pathlib import Path

import duckdb
import pytest

LAB = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(LAB))
from roll_call import ORDERS, roll_call  # noqa: E402

KIND = """
    CASE WHEN s.sector = 'Financial services' THEN 'Financial'
         WHEN s.sector IS NULL THEN 'Not decided yet'
         ELSE 'Other'
    END
"""


@pytest.fixture
def brokerage():
    """Return a new database in memory, with the tables made and filled."""
    database = duckdb.connect()
    for name in ["tables.sql", "load.sql"]:
        database.execute((LAB / name).read_text(encoding="utf-8"))
    return database


@pytest.mark.parametrize("condition", [
    "s.sector = 'Financial services'",
    "s.sector <> 'Financial services'",
    "o.limit_ngn > 60",
    "o.channel = 'APP'",
    "o.note ILIKE '%urgent%'",
])
def test_the_three_answers_add_up(brokerage, condition):
    found = roll_call(brokerage, ORDERS, condition)
    assert found["yes"] + found["no"] + found["cannot say"] == found["all"] == 14


def test_the_first_report_left_two_orders_out(brokerage):
    found = roll_call(brokerage, ORDERS, "s.sector = 'Financial services'")
    assert found == {"yes": 4, "no": 8, "cannot say": 2, "all": 14}


@pytest.mark.parametrize("kind, expected", [("Financial", 4), ("Other", 8), ("Not decided yet", 2)])
def test_every_order_has_a_group(brokerage, kind, expected):
    question = f"SELECT count(*) FROM {ORDERS} WHERE {KIND} = ?"
    assert brokerage.execute(question, [kind]).fetchone() == (expected,)


def test_one_blank_in_the_list_empties_the_answer(brokerage):
    question = "SELECT count(*) FROM securities WHERE sector NOT IN ('Oil and gas', NULL)"
    assert brokerage.execute(question).fetchone() == (0,)
