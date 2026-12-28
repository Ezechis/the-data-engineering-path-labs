"""How old is the newest history in the depot?"""

from datetime import date


def days_old(names: list[str], today: date) -> int | None:
    """Return how many days lie between the newest history and today, or None if there is no history."""
    days = [date.fromisoformat(name.removeprefix("history/")[:10]) for name in names if name.startswith("history/")]
    return (today - max(days)).days if days else None
