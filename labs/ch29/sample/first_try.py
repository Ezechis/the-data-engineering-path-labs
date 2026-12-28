"""A first try. It takes the last name in the list."""

from datetime import date


def days_old(names: list[str], today: date) -> int:
    newest = date.fromisoformat(names[-1].removeprefix("history/")[:10])
    return (today - newest).days
