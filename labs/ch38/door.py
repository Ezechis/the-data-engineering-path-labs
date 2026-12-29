"""The door of the exchange, where the closing prices are put up every evening.

    python door.py                          what hangs there just now?
    python door.py closing-2027-01-28.csv   read it

It takes the exchange some minutes to put up a list. When it is complete, a second, empty file is put beside it, with
.done at the end of its name.
"""

import csv
import sys
from pathlib import Path

import town

HERE = Path(__file__).resolve().parent
PUT_UP = "17:40"                                # when the list is complete, on a day on which week.csv says nothing


class Busy(Exception):
    """The exchange's machine has no time just now."""


def lines_of(day: str) -> list[str]:
    """Return the list of a day, as the exchange would put it up at this moment."""
    with open(HERE / "exchange" / "closing.csv", encoding="utf-8", newline="") as file:
        lines = [f"{line['symbol']},{line['close']}\n" for line in csv.DictReader(file) if line["day"] == day]
    if town.happens("wrong") and day == f"{town.now():%Y-%m-%d}":
        lines = [line.replace("78.16", "7.82") for line in lines]
    return ["symbol,close\n", *lines]


def look() -> dict[str, str]:
    """Return everything that hangs at the door: each name, and what is written there."""
    if town.happens("busy"):
        raise Busy("the exchange says: too many visitors, come back later")
    with open(HERE / "exchange" / "closing.csv", encoding="utf-8", newline="") as file:
        days = sorted({line["day"] for line in csv.DictReader(file)})
    posting = {f"{begins:%Y-%m-%d}": (begins, ends) for begins, ends in town.times("posting")}
    there = {}
    for day in days:
        begins, ends = posting.get(day, (town.on(day, PUT_UP), town.on(day, PUT_UP)))
        if town.now() >= ends:
            there |= {f"closing-{day}.csv": "".join(lines_of(day)), f"closing-{day}.csv.done": ""}
        elif town.now() >= begins:
            there[f"closing-{day}.csv"] = "".join(lines_of(day)[:3])
    return there


if __name__ == "__main__":
    if len(sys.argv) > 2:
        sys.exit(__doc__)
    try:
        found = look()
    except Busy as problem:
        sys.exit(str(problem))
    if len(sys.argv) == 2:
        sys.exit(f"{sys.argv[1]} is not there") if sys.argv[1] not in found else print(found[sys.argv[1]], end="")
    else:
        newest = sorted({name[:18] for name in found})[-2:]       # the lists of two days are enough to see
        for name, text in sorted(found.items()):
            if name[:18] in newest:
                print(f"{name:<30} {len(text.splitlines())} lines")
