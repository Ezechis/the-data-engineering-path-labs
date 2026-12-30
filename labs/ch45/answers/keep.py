"""One more rule, for the plan and not for the file: no plan gives a depot back while something lies in it.

    python answers/keep.py
"""

import sys

sys.path.insert(0, ".")
import rent


def not_with_something_in_it(steps: list[tuple[str, str, str]], have: dict) -> list[str]:
    """Return what this rule has to say."""
    return [f"{name}: {have[name]['gigabytes']} gigabytes lie in it. Empty it by hand first, or put it back into the file"
            for sign, name, _ in steps if sign == "-" and name.startswith("depot.") and have[name]["gigabytes"]]


have = rent.load("rented.json")
for line in not_with_something_in_it(rent.plan(rent.wanted(), have, set(rent.load("remembered.json"))), have):
    print(f"  NO  {line}")
