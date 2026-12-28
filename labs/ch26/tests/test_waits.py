"""What Chapter 26 says about waiting, checked."""

from collections import defaultdict
from functools import cache

import pytest
from everybody_again import queue_lengths
from how_busy import one_server, percentile
from make_visits import BAD_DAY, visits

PROMISED_MS = 500


@cache
def waits(per_second: float, needs_ms: float = 20) -> list[float]:
    return [end - came for came, end in one_server(per_second, needs_ms)]


def test_a_percentile_is_one_of_the_waits():
    assert [percentile([30, 10, 20, 40], share) for share in (0.25, 0.5, 0.99)] == [10, 20, 40]


def test_the_month_keeps_the_promise_and_one_day_does_not():
    days = defaultdict(list)
    for day, _, _, ms in visits():
        days[day].append(ms <= 1000)
    everything = [good for day in days.values() for good in day]
    assert sum(everything) / len(everything) >= 0.99
    assert [day for day, good in days.items() if sum(good) / len(good) < 0.99] == [BAD_DAY]


def test_the_promise_holds_at_40_requests_a_second():
    assert percentile(waits(40), 0.99) <= PROMISED_MS


def test_the_promise_breaks_at_42():
    assert percentile(waits(42), 0.99) > PROMISED_MS


def test_half_the_work_is_worth_twice_the_visitors():
    assert percentile(waits(80, needs_ms=10), 0.99) == pytest.approx(percentile(waits(40), 0.99) / 2)


def test_asking_again_keeps_the_queue_alive():
    assert queue_lengths(tries=1)[60] == 0
    assert queue_lengths(tries=3)[60] > queue_lengths(tries=3)[30] > 1000
    assert queue_lengths(tries=3, looks_first=True)[60] == 0
