"""Four bags on a lorry, and two ways to unload it. Look at the order of the lines.

    python slowly.py lane        everything onto the lane first
    python slowly.py chain       from hand to hand
"""

import sys

LORRY = [50, 49, 12, 50]                                # what each bag weighs, in kilograms


def take():
    """Take the bags off the lorry."""
    for number, kilos in enumerate(LORRY, start=1):
        print(f"bag {number}: taken off the lorry")
        yield number, kilos


def look(bags):
    """Let through what is a full bag."""
    for number, kilos in bags:
        good = kilos > 45
        print(f"bag {number}: {kilos} kg, {'good' if good else 'put aside'}")
        if good:
            yield number, kilos


bags = take()
if sys.argv[1:] == ["lane"]:
    bags = list(bags)
chain = look(bags)
print("Everybody stands ready.")
for number, _ in chain:
    print(f"bag {number}: on the shelf")
