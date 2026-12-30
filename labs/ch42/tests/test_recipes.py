"""Small questions, of which one knows at a glance what they are made of."""

import pytest

import recipes

KNOWN = {"trades": ["day", "branch", "quantity", "price"], "rates": ["day", "currency", "central"]}


def test_a_value_is_followed_through_a_sum_and_a_new_name():
    found = recipes.read("SELECT branch, sum(quantity * price) AS naira FROM trades GROUP BY branch", KNOWN)
    assert found.values["naira"] == {("trades", "quantity"), ("trades", "price")}


def test_it_goes_on_behind_a_with():
    found = recipes.read("WITH t AS (SELECT day, quantity * 2 AS twice FROM trades) SELECT twice + 1 AS more FROM t", KNOWN)
    assert found.values == {"more": {("trades", "quantity")}}


@pytest.mark.parametrize("rest", ["WHERE branch = 'KAN'", "GROUP BY branch", "GROUP BY day HAVING max(branch) = 'KAN'"])
def test_what_decides_about_rows_is_kept_apart(rest):
    found = recipes.read(f"SELECT max(price) AS most FROM trades {rest}", KNOWN)
    assert found.values["most"] == {("trades", "price")} and ("trades", "branch") in found.rows


def test_both_sides_of_a_join_decide():
    found = recipes.read("SELECT t.price / r.central AS dollars FROM trades AS t JOIN rates AS r ON r.day = t.day", KNOWN)
    assert found.rows == {("trades", "day"), ("rates", "day")}


def test_a_star_is_taken_apart():
    assert list(recipes.read("SELECT * FROM rates", KNOWN).values) == KNOWN["rates"]


def test_a_table_is_made_after_what_it_needs():
    plan = recipes.order()
    assert plan.index("dollar") < plan.index("trades_valued") < plan.index("evening_page")


def test_a_question_about_something_that_is_gone_has_no_answer():
    assert recipes.can_answer("SELECT day, no_such_column FROM dollar") is None
