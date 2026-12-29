"""The town outside, with a clock of its own. Nobody can wait for the evening in a lab.

    python town.py                          what time is it?
    python town.py "2027-01-25 17:45"       from now on it is this time

week.csv says what happens in the town: when the exchange puts up its list, when its machine is busy, and when the
light goes. The programs of the evening do not know that file. They can only go and look, as in life.
"""

import csv
import os
import sys
from datetime import date, datetime, time, timedelta
from pathlib import Path

HERE = Path(__file__).resolve().parent
CLOCK = Path("clock.txt")


def now() -> datetime:
    """Look at the town's clock."""
    return datetime.fromisoformat(CLOCK.read_text(encoding="utf-8").strip())


def set_to(moment: datetime) -> None:
    """Move the hands of the clock."""
    CLOCK.write_text(f"{moment:%Y-%m-%d %H:%M}\n", encoding="utf-8", newline="\n")


def times(what: str) -> list[tuple[datetime, datetime]]:
    """Return when something begins and ends, for each day on which it happens."""
    with open(HERE / "week.csv", encoding="utf-8", newline="") as file:
        lines = [line for line in csv.DictReader(file) if line["what"] == what]
    return [(on(line["day"], line["from"]), on(line["day"], line["until"])) for line in lines]


def on(day: str | date, clock: str) -> datetime:
    """Put a day and a time together."""
    return datetime.combine(date.fromisoformat(str(day)), time.fromisoformat(clock))


def happens(what: str) -> bool:
    """Is this going on in the town just now?"""
    return any(begins <= now() < ends for begins, ends in times(what))


def wait(minutes: int = 0) -> None:
    """Let some minutes go by. If the light goes, the program is gone too, and it cannot say goodbye."""
    until = now() + timedelta(minutes=minutes)
    for begins, ends in times("dark"):
        if begins <= until and now() < ends:
            set_to(max(begins, now()))
            sys.stdout.flush()
            os._exit(137)
    set_to(until)


if __name__ == "__main__":
    if len(sys.argv) > 2:
        sys.exit(__doc__)
    if len(sys.argv) == 2:
        set_to(datetime.fromisoformat(sys.argv[1]))
    print(f"{now():%A %d %B, %H:%M}")
