"""May we rent what stands in rent/wanted.toml? This program rents nothing. It says what it would cost, and what is wrong.

    python src/wish.py
"""

import csv
import sys
import tomllib
from pathlib import Path

from cost import numbers


def wanted(path: str = "rent/wanted.toml") -> tuple[float, dict[str, dict]]:
    """Return the budget, and what we want, as {"depot.share": {...}}."""
    kinds = tomllib.loads(Path(path).read_text(encoding="utf-8"))
    budget = kinds.pop("budget")["all"]["dollars"]
    return budget, {f"{kind}.{name}": thing for kind, things in kinds.items() for name, thing in things.items()}


def countries(path: str = "rent/yes.csv") -> set[str]:
    """Return the places to which somebody has said yes, for data about people."""
    with open(path, encoding="utf-8", newline="") as file:
        return {line["region"] for line in csv.DictReader(file) if line["who_said_yes"] and line["on"]}


def a_month(name: str, thing: dict, number: dict[str, float]) -> float:
    """What will it cost in a month?"""
    if name.startswith("depot."):
        return thing["gigabytes"] * number["a gigabyte for a month"]
    return thing["hours_a_month"] * number["an hour of a computer"]


def wrong(name: str, thing: dict, yes: set[str]) -> list[str]:
    """Return every rule that one thing breaks."""
    checks = [
        (thing.get("bought_for") and thing.get("owner"), "nobody has written down what it is for, and who answers for it"),
        (thing.get("public") is False, "it does not say public = false, so anybody could read it"),
        ("people" in thing, "it does not say whether anything about a person is in it"),
        (not thing.get("people") or thing.get("region") in yes,
         f"there are people in it, and nobody has said yes to {thing.get('region')}. rent/yes.csv"),
        (not name.startswith("computer.") or thing.get("off_after_minutes", 10**6) <= 30, "it does not go off by itself within 30 minutes"),
    ]
    return [f"{name}: {what}" for good, what in checks if not good]


def main() -> None:
    """Print each wish with its price, and every broken rule."""
    number, yes, (budget, things) = numbers(), countries(), wanted()
    price = {name: a_month(name, thing, number) for name, thing in things.items()}
    for name, dollars in price.items():
        print(f"  {name:<22}{dollars:>7.2f} dollars a month")
    broken = [what for name, thing in things.items() for what in wrong(name, thing, yes)]
    broken += ["all together: more than the budget"] if sum(price.values()) > budget else []
    print(f"  Together {sum(price.values()):.2f} dollars a month, and the budget is {budget}")
    for what in broken:
        print(f"  NO  {what}")
    sys.exit(1 if broken else 0)


if __name__ == "__main__":
    main()
