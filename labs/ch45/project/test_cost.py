"""The price of a month, and what we may rent. The gate asks this of every change, so a bad wish never gets into the shared main."""

import cost
import pytest
import wish

NUMBER = {"evenings in a month": 20, "minutes for an evening": 6, "hours that we look after it": 5, "an hour of ours": 6000, "a dollar": 1500,
          "a gigabyte for a month": 0.02, "an hour of a computer": 0.5, "a terabyte read": 6, "free each month": 1024, "least for a question": 0.01}
GOOD = {"region": "af-south-1", "gigabytes": 1, "public": False, "people": False, "bought_for": "a test", "owner": "ada"}


def test_a_month_is_added_up_line_by_line():
    assert [round(row.dollars, 2) for row in cost.month(NUMBER, copy=10, tables=0.001, questions=200)] == [0.20, 1.00, 0.00, 20.00]


def test_a_warehouse_costs_something_only_after_the_first_terabyte():
    assert cost.month(NUMBER, copy=0, tables=20.48, questions=100)[2].dollars == pytest.approx(6)


def test_look_again_is_where_a_rented_thing_costs_an_hour_of_ours():
    assert cost.look_again(NUMBER) == pytest.approx((200, 24))


def test_a_number_that_nobody_can_explain_is_refused(tmp_path):
    (tmp_path / "numbers.csv").write_text("name,value,unit,where_from\na dollar,1390,naira,\n", encoding="utf-8")
    with pytest.raises(ValueError, match="a dollar"):
        cost.numbers(str(tmp_path / "numbers.csv"))


@pytest.mark.parametrize("change, said", [
    ({"public": True}, "anybody could read it"),
    ({"owner": ""}, "who answers for it"),
    ({"people": True}, "nobody has said yes to af-south-1"),
])
def test_each_rule_refuses_what_it_is_there_for(change, said):
    assert said in " ".join(wish.wrong("depot.test", GOOD | change, set()))


def test_people_may_go_where_somebody_has_said_yes():
    assert wish.wrong("depot.test", GOOD | {"people": True}, {"af-south-1"}) == []


def test_nothing_is_wrong_with_what_we_want_today():
    number, yes, (budget, things) = cost.numbers(), wish.countries(), wish.wanted()
    assert [what for name, thing in things.items() for what in wish.wrong(name, thing, yes)] == []
    assert sum(wish.a_month(name, thing, number) for name, thing in things.items()) <= budget
