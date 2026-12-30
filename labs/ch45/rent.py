"""Rent what stands in a file, and nothing else.

    python rent.py plan       hold wanted.toml against what is rented, and say what would happen and what it would cost
    python rent.py apply      do it, if no rule is broken
    python rent.py give-back computer.trial-2         by hand, and only for what stands in no file of ours

The landlord is a small file here, rented.json. remembered.json has the names of what this program has rented.
"""

import json
import sys
import tomllib
from pathlib import Path

import rules

A_GIGABYTE, A_TERABYTE_READ, DAYS = 0.025, 6.25, 30                   # dollars. The first one is invented


def wanted() -> dict[str, dict]:
    """Return what the file asks for, as {"computer.evening": {...}}."""
    kinds = tomllib.loads(Path("wanted.toml").read_text(encoding="utf-8"))
    return {f"{kind}.{name}": thing for kind, things in kinds.items() for name, thing in things.items()}


def load(path: str) -> dict:
    """Return what a file in JSON holds."""
    return json.loads(Path(path).read_text(encoding="utf-8"))


def a_month(name: str, thing: dict) -> float:
    """What will it cost in a month? For a warehouse, the most that its limit lets through."""
    match name.split(".")[0]:
        case "depot":
            return thing["gigabytes"] * A_GIGABYTE
        case "computer":
            return thing["hours_a_month"] * thing["an_hour"]
        case "warehouse" if "most_gigabytes_a_day" in thing:
            return max(thing["most_gigabytes_a_day"] * DAYS / 1024 - 1, 0) * A_TERABYTE_READ
        case "warehouse":
            return float("inf")
    return 0.0


def said(dollars: float) -> str:
    """Return a sum as one says it."""
    return "without a limit" if dollars == float("inf") else f"{dollars:.2f} dollars a month"


def plan(want: dict, have: dict, ours: set[str]) -> list[tuple[str, str, str]]:
    """Return what has to happen: a sign, a name, and what is different."""
    steps = [("+", name, "") for name in want.keys() - have.keys()]
    steps += [("-", name, "") for name in (have.keys() & ours) - want.keys()]
    steps += [("?", name, "rented, and in no file of ours") for name in have.keys() - ours - want.keys()]
    for name in want.keys() & have.keys():
        for key in sorted(want[name].keys() | have[name].keys()):
            before, after = have[name].get(key), want[name].get(key)
            if before != after:
                steps.append(("~", name, f"{key}: {before} -> {after}"))
    return sorted(steps, key=lambda step: ("+~-?".index(step[0]), step[1:]))


def main(do_it: bool) -> None:
    """Print the plan, its price and every broken rule. Then stop, or do it."""
    want, have, ours = wanted(), load("rented.json"), set(load("remembered.json"))
    steps = plan(want, have, ours)
    for sign, name, what in steps:
        price = "" if sign == "~" else said(a_month(name, want.get(name) or have[name]))
        print(f"  {sign} {name:<20}{what or price}{f', {price}' if sign == '?' else ''}")
    print("  Nothing to do. What is rented is what stands in the file." if not steps else "")
    dollars, most = sum(a_month(name, thing) for name, thing in want.items()), want["budget.all"]["dollars"]
    print(f"  All that is in the file, at most: {said(dollars)}. The budget is {most}")
    wrong = [f"{name}: {what}" for name, thing in sorted(want.items()) for what in rules.broken(name, thing)]
    wrong += [f"all together: more than the budget of {most} dollars"] if dollars > most else []
    for line in wrong:
        print(f"  NO  {line}")
    if wrong:
        sys.exit("Nothing has been rented, and nothing given back.")
    if do_it:
        strangers = {name: thing for name, thing in have.items() if name not in ours and name not in want}
        Path("rented.json").write_text(json.dumps(want | strangers, indent=2) + "\n", encoding="utf-8")
        Path("remembered.json").write_text(json.dumps(sorted(want), indent=2) + "\n", encoding="utf-8")
        print("  Done.")


def give_back(name: str) -> None:
    """Give back one thing that nobody has written down."""
    have = load("rented.json")
    if name not in have or name in load("remembered.json"):
        sys.exit(f"{name}: not rented, or it is ours. Then take it out of wanted.toml")
    Path("rented.json").write_text(json.dumps({other: thing for other, thing in have.items() if other != name}, indent=2) + "\n", encoding="utf-8")
    print(f"  {name} is given back.")


if __name__ == "__main__":
    match sys.argv[1:]:
        case ["plan"]:
            main(do_it=False)
        case ["apply"]:
            main(do_it=True)
        case ["give-back", name]:
            give_back(name)
        case _:
            sys.exit(__doc__)
