"""What may a card do? The landlord reads the rights, and answers yes or no.

    python rights.py all                      every card at every door
    python rights.py why CARD "DOOR" [--from PLACE]     which line has decided it
    python rights.py compare                  what a card may do, beside what was meant in meant.csv

The files in rights/ are written in the language of Amazon's rights (IAM policies). cards.csv says which files belong to
a card, and doors.csv has the things that one can try. Nothing here talks to anybody outside this computer.
"""

import argparse
import csv
import json
import re
import sys
from dataclasses import dataclass
from pathlib import Path

HERE = Path(__file__).resolve().parent
PLACES = {"inside": "vpce-0naija", "laptop": "none"}        # where a question can come from (second reading A)


@dataclass(frozen=True)
class Line:
    """One statement of one file."""

    file: str
    name: str
    effect: str
    actions: tuple[str, ...]
    things: tuple[str, ...]
    condition: dict


def as_list(value: str | list[str]) -> tuple[str, ...]:
    """In these files, one word may stand alone, without a list around it."""
    return (value,) if isinstance(value, str) else tuple(value)


def fits(pattern: str, value: str) -> bool:
    """Compare with a pattern in which * stands for anything, and ? for one character."""
    return re.fullmatch(re.escape(pattern).replace(r"\*", ".*").replace(r"\?", "."), value) is not None


def read(file: Path) -> list[Line]:
    """Return the statements of one file."""
    return [Line(file.name, one["Sid"], one["Effect"], as_list(one["Action"]), as_list(one["Resource"]), one.get("Condition", {}))
            for one in json.loads(file.read_text(encoding="utf-8"))["Statement"]]


def applies(line: Line, action: str, thing: str, place: str) -> bool:
    """Is this line about this question at all?"""
    seen = {"aws:SourceVpce": PLACES[place]}
    held = all((seen[key] == value) == (word == "StringEquals") for word, pairs in line.condition.items() for key, value in pairs.items())
    return held and any(fits(one.lower(), action.lower()) for one in line.actions) and any(fits(one, thing) for one in line.things)


def decide(lines: list[Line], action: str, thing: str, place: str = "inside") -> tuple[bool, list[Line]]:
    """Answer one question. A no beats every yes, and where nobody has said anything, the answer is no."""
    about = [line for line in lines if applies(line, action, thing, place)]
    forbidden = [line for line in about if line.effect == "Deny"]
    return (False, forbidden + [line for line in about if line.effect == "Allow"]) if forbidden else (bool(about), about)


def cards(folder: Path = HERE) -> dict[str, list[Line]]:
    """Return {card: its lines}."""
    with open(folder / "cards.csv", encoding="utf-8", newline="") as file:
        return {row["card"]: [line for name in row["files"].split() for line in read(folder / "rights" / f"{name}.json")]
                for row in csv.DictReader(file)}


def doors(folder: Path = HERE) -> dict[str, tuple[str, str]]:
    """Return {door in words: (action, thing)}."""
    with open(folder / "doors.csv", encoding="utf-8", newline="") as file:
        return {row["door"]: (row["action"], row["thing"]) for row in csv.DictReader(file)}


def meant(folder: Path = HERE) -> dict[tuple[str, str], bool]:
    """Return {(card, door): was it meant to be allowed?}, as a person has written it down."""
    with open(folder / "meant.csv", encoding="utf-8", newline="") as file:
        return {(card, row["door"]): answer == "yes" for row in csv.DictReader(file) for card, answer in row.items() if card != "door"}


def different(held: dict[str, list[Line]], folder: Path = HERE) -> list[str]:
    """Return where a card may do more than was meant, or less."""
    ways = doors(folder)
    return [f"{card} {'may' if not wanted else 'may not'}: {door}"
            for (card, door), wanted in meant(folder).items() if decide(held[card], *ways[door])[0] != wanted]


def table() -> list[str]:
    """Every card at every door."""
    held, ways = cards(), doors()
    lines = [f"{'':29}" + "".join(f"{card:>11}" for card in held)]
    return lines + [f"{door:29}" + "".join(f"{'yes' if decide(own, *way)[0] else '-':>11}" for own in held.values()) for door, way in ways.items()]


def main(words: list[str]) -> int:
    """Do what was asked for."""
    asked = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    asked.add_argument("what", choices=["all", "why", "compare"])
    asked.add_argument("card", nargs="?")
    asked.add_argument("door", nargs="?")
    asked.add_argument("--from", dest="place", choices=PLACES, default="inside")
    said = asked.parse_args(words)
    if said.what == "all":
        print("\n".join(table()))
    elif said.what == "compare":
        found = different(cards())
        print("\n".join(found) or "every card may do what was meant, and nothing else")
        return 1 if found else 0
    else:
        yes, lines = decide(cards()[said.card], *doors()[said.door], said.place)
        print("YES" if yes else "NO")
        for line in lines:
            print(f"    {line.effect:5}  {line.file}, {line.name}")
        if not lines:
            print("    no line says anything about it")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
