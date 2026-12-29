"""When is a trade paid? On the next working day. Until May 2026 it was the second one. A holiday is no working day."""

from datetime import date, timedelta

NEW_RULE = date(2026, 6, 1)                             # the first day of trading for which one working day is enough


def settled_on(day: date, holidays: set[date]) -> date:
    """Return the day on which shares and money change hands."""
    left = 1 if day >= NEW_RULE else 2
    while left:
        day += timedelta(days=1)
        if day.weekday() < 5 and day not in holidays:
            left -= 1
    return day
