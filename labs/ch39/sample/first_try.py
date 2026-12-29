from datetime import date

from settled import settled_on


def test_monday():
    assert settled_on(date(2027, 1, 25), set()) == date(2027, 1, 26)


def test_over_the_weekend():
    assert settled_on(date(2027, 1, 29), set()) == date(2027, 2, 1)
