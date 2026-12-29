"""One test, on seven days. Does it always say the same?

    python sometimes.py
"""

from datetime import date, timedelta

from settled import settled_on


def test_with_todays_date(today: date) -> bool:
    """This is how it was written, on a Monday: whatever I sell today is paid tomorrow."""
    return settled_on(today, set()) == today + timedelta(days=1)


def test_with_a_date_of_its_own(today: date) -> bool:
    """The same thought, with a day that is written down. It does not care what day it is."""
    return settled_on(date(2027, 1, 25), set()) == date(2027, 1, 26)


if __name__ == "__main__":
    for number in range(7):
        today = date(2027, 1, 25) + timedelta(days=number)
        answers = ["green" if test(today) else "RED" for test in (test_with_todays_date, test_with_a_date_of_its_own)]
        print(f"{today:%A}".ljust(12), *(answer.ljust(7) for answer in answers))
