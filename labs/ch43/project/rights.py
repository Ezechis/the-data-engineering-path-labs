"""What may each card do in the depot? The files in rights/ say it, and this program reads them.

    python src/rights.py all            every card at every door
    python src/rights.py compare        what a card may do, beside what we meant in rights/meant.csv

The files are written as Amazon wants them, so they could move there as they are. Three rules: a no beats every yes,
a yes opens only what it names, and where nobody has said anything, the answer is no.
"""

import csv
import json
import re
import sys
from pathlib import Path
from typing import NamedTuple

HOME = Path("rights")


class Line(NamedTuple):
    """One statement of one file."""

    name: str
    effect: str
    actions: list[str]
    things: list[str]


def fits(pattern: str, value: str) -> bool:
    """Compare with a pattern in which a star stands for anything."""
    return re.fullmatch(re.escape(pattern).replace(r"\*", ".*"), value) is not None


def read(file: Path) -> list[Line]:
    """Return the statements of one file. One word may stand alone, without a list around it."""
    def listed(value: str | list[str]) -> list[str]:
        return [value] if isinstance(value, str) else value
    return [Line(f"{file.name}, {one['Sid']}", one["Effect"], listed(one["Action"]), listed(one["Resource"]))
            for one in json.loads(file.read_text(encoding="utf-8"))["Statement"]]


def decide(lines: list[Line], action: str, thing: str) -> tuple[bool, str]:
    """Return the answer, and the line that has decided."""
    about = [line for line in lines if any(fits(one, action) for one in line.actions) and any(fits(one, thing) for one in line.things)]
    about.sort(key=lambda line: line.effect != "Deny")
    if not about:
        return False, "no line says anything about it"
    return about[0].effect == "Allow", about[0].name


def rows(file: Path) -> list[dict[str, str]]:
    """Return the rows of a small list."""
    with open(file, encoding="utf-8", newline="") as opened:
        return list(csv.DictReader(opened))


def cards(home: Path = HOME) -> dict[str, list[Line]]:
    """Return {card: its lines}."""
    return {row["card"]: [line for name in row["files"].split() for line in read(home / f"{name}.json")] for row in rows(home / "cards.csv")}


def different(home: Path = HOME) -> list[str]:
    """Return where a card may do more than we meant, or less."""
    held, found = cards(home), []
    for row in rows(home / "meant.csv"):
        for card, lines in held.items():
            may, why = decide(lines, row["action"], f"arn:aws:s3:::{row['thing']}")
            if may != (row[card] == "yes"):
                found.append(f"{card} {'may' if may else 'may not'}: {row['door']} ({why})")
    return found


def main(words: list[str]) -> int:
    """Do what was asked for."""
    if words == ["all"]:
        held = cards()
        print(f"{'':32}" + "".join(f"{card:>11}" for card in held))
        for row in rows(HOME / "meant.csv"):
            answers = [decide(lines, row["action"], f"arn:aws:s3:::{row['thing']}")[0] for lines in held.values()]
            print(f"{row['door']:32}" + "".join(f"{'yes' if yes else '-':>11}" for yes in answers))
        return 0
    if words == ["compare"]:
        found = different()
        print("\n".join(found) or "every card may do what we meant, and nothing else")
        return 1 if found else 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
