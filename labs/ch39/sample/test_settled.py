from datetime import date

import pytest
from settled import settled_on

EASTER = {date(2027, 3, 26), date(2027, 3, 29)}


@pytest.mark.parametrize(("day", "holidays", "expected"), [
    (date(2027, 1, 25), set(), date(2027, 1, 26)),              # Monday: Tuesday
    (date(2027, 1, 28), set(), date(2027, 1, 29)),              # Thursday: Friday
    (date(2027, 1, 29), set(), date(2027, 2, 1)),               # Friday: over the weekend to Monday
    (date(2026, 5, 29), set(), date(2026, 6, 2)),               # the last day of the old rule, as the circular says
    (date(2026, 6, 1), set(), date(2026, 6, 2)),                # the first day of the new one, and the same Tuesday
    (date(2027, 3, 25), EASTER, date(2027, 3, 30)),             # two holidays, with a weekend between them
])
def test_the_day_on_which_a_trade_is_paid(day, holidays, expected):
    assert settled_on(day, holidays) == expected
