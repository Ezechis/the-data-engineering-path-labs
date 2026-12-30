"""Small months, whose bills one can work out in one's head."""

from datetime import datetime, timedelta

import pytest
import rent
import rules
from choose import out
from jump import Hour, rings
from three_ways import Question, by_reading, by_running, hours_running

PRICE = {"a terabyte read": 6.25, "free each month": 1024, "least for a question": 0.01, "an hour of running": 2.0, "least for a start": 60}
NINE = datetime(2027, 4, 1, 9)
GOOD = {"region": "af-south-1", "tags": {"bought_for": "evening", "owner": "ada"}}


def ask(minute: float, seconds: float = 10, gigabytes: float = 1) -> Question:
    """One question, so many minutes after nine."""
    return Question(NINE + timedelta(minutes=minute), "people", seconds, gigabytes)


def test_the_first_terabyte_costs_nothing():
    assert by_reading([ask(0, gigabytes=1024)], PRICE) == 0
    assert by_reading([ask(0, gigabytes=1024), ask(1, gigabytes=2048)], PRICE) == 12.50


def test_a_very_small_question_is_paid_like_ten_megabytes():
    many = [ask(0, gigabytes=1024)] + [ask(n, gigabytes=0.0001) for n in range(102_400)]
    assert by_reading(many, PRICE) == pytest.approx(6.25)


def test_who_wakes_the_warehouse_pays_for_a_minute_at_least():
    assert hours_running([ask(0, seconds=1)], sleep=5) == pytest.approx(1 / 60)


def test_ten_quick_questions_in_a_row_are_one_start_and_ten_far_apart_are_ten():
    together, apart = [ask(n / 2) for n in range(10)], [ask(n * 10) for n in range(10)]
    assert hours_running(together, sleep=60) * 3600 == 9 * 30 + 10 + 60
    assert hours_running(apart, sleep=60) * 3600 == pytest.approx(10 * 70)


def test_a_question_every_minute_never_lets_it_sleep():
    assert by_running([ask(n) for n in range(24 * 60)], PRICE) == pytest.approx(48, abs=0.05)


def hours(*dollars: float) -> list[Hour]:
    """Hours in a row, each with its price."""
    return [Hour(NINE + timedelta(hours=n), price) for n, price in enumerate(dollars)]


def test_an_hour_like_no_other_rings_and_then_it_is_quiet_for_a_day():
    found = rings(hours(*[0.5] * 48, *[9.0] * 30))
    assert [hour.begins - NINE for hour, _ in found] == [timedelta(hours=48)]


def test_what_is_dear_every_evening_does_not_ring():
    assert rings(hours(*([0.1] * 20 + [5.0] + [0.1] * 3) * 9)) == []


def test_what_grows_slowly_does_not_ring_either():
    """So the alarm does not replace the budget."""
    assert rings(hours(*[0.5 * 1.01**n for n in range(400)])) == []


@pytest.mark.parametrize("change, words", [
    ({"tags": {"bought_for": "evening"}}, "answers for it"),
    ({"region": "eu-west-1"}, "eu-west-1"),
    ({"public": True}, "anybody"),
])
def test_each_rule_is_heard_when_it_alone_is_broken(change, words):
    assert rules.broken("depot.x", GOOD) == []
    [said] = rules.broken("depot.x", GOOD | change)
    assert words in said


def test_a_computer_has_to_go_off_and_a_warehouse_needs_a_limit():
    assert len(rules.broken("computer.x", GOOD)) == len(rules.broken("warehouse.x", GOOD)) == 1
    assert rules.broken("computer.x", GOOD | {"off_after_minutes": 10}) == rules.broken("warehouse.x", GOOD | {"most_gigabytes_a_day": 9}) == []


def test_the_plan_gives_back_only_what_is_ours():
    want, have = {"depot.a": GOOD}, {"depot.b": GOOD, "depot.c": GOOD}
    assert [step[:2] for step in rent.plan(want, have, {"depot.b"})] == [("+", "depot.a"), ("-", "depot.b"), ("?", "depot.c")]
    assert rent.plan(want, want, {"depot.a"}) == []


def test_no_number_of_points_makes_up_for_a_must():
    assert out([{"must": "at home", "best": "no", "other": "yes"}]) == {"best": "at home? no"}
