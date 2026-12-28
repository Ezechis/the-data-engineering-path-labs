"""Turn a time on somebody's wall into a moment, or say why not.

    python3 moments.py
"""

from datetime import UTC, datetime
from zoneinfo import ZoneInfo


def moment(written, place):
    """Return the moment, by the clock that the whole world shares. Refuse a time that was there twice, or never."""
    wall = datetime.fromisoformat(written)
    zone = ZoneInfo(place)
    first = wall.replace(tzinfo=zone, fold=0).astimezone(UTC)
    second = wall.replace(tzinfo=zone, fold=1).astimezone(UTC)
    if first == second:
        return first
    if first.astimezone(zone).replace(tzinfo=None) == wall:
        raise ValueError(f"{written} was there twice in {place}: at {first:%H:%M} and at {second:%H:%M} UTC")
    raise ValueError(f"{written} was never there in {place}")


def main():
    """Try the nights when London moves its clocks, and Lagos does not."""
    plain = datetime.fromisoformat("2026-10-25 01:30").replace(tzinfo=ZoneInfo("Europe/London"))
    print(f"Python, if nobody asks: {plain.astimezone(UTC):%Y-%m-%d %H:%M} UTC")
    for place in "Europe/London", "Africa/Lagos":
        for written in "2026-03-29 01:30", "2026-07-01 01:30", "2026-10-25 01:30":
            try:
                print(f"{written} in {place} is {moment(written, place):%Y-%m-%d %H:%M} UTC")
            except ValueError as problem:
                print(f"REFUSED: {problem}")


if __name__ == "__main__":
    main()
