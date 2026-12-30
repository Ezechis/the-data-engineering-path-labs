"""Would anybody notice? Spoil every line of the rights once, and see whether meant.csv finds it.

    python prove.py

Each line is taken away once. Each yes is made too wide twice: once with every action, and once with every thing.
Nothing in rights/ is changed. It all happens in memory.
"""

import sys
from collections import defaultdict
from dataclasses import replace

from rights import Line, cards, different


def spoiled(line: Line) -> dict[str, Line | None]:
    """Return the ways in which one line can be wrong."""
    wider = {"with every action": replace(line, actions=("*",)), "for every thing": replace(line, things=("*",))}
    return {"taken away": None, **(wider if line.effect == "Allow" else {})}


def main() -> int:
    """Spoil, look, and say what nobody would notice."""
    held, tried, missed = cards(), 0, defaultdict(list)
    del held["everything"]                                   # nobody has written down what that one is for
    for card, lines in held.items():
        for number, line in enumerate(lines):
            for how, other in spoiled(line).items():
                tried += 1
                own = [*lines[:number], *([other] if other else []), *lines[number + 1:]]
                if different(held | {card: own}) == different(held):
                    missed[f"{line.file}, {line.name}, {how}"].append(card)
    print(f"{tried} times something was wrong, and {tried - sum(map(len, missed.values()))} times it was noticed.")
    for what, whose in missed.items():
        print(f"  not noticed: {what} ({', '.join(whose)})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
