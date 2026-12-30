"""The invented month has to be what the chapter says it is."""

import pytest

import make_month


def test_the_forty_ran_from_friday_noon_to_tuesday_at_eight():
    far = [line for line in make_month.hour_by_hour() if line[2] == make_month.OREGON]
    assert len(far) == 92 and f"{far[0][0]:%a %H}" == "Fri 12"
    assert sum(line[4] for line in far) == pytest.approx(15_088)


def test_nobody_works_on_a_holiday():
    small = {line[0].date() for line in make_month.hour_by_hour() if line[1] == "computer, small"}
    assert not small & make_month.HOLIDAYS and all(day.weekday() < 5 for day in small)
