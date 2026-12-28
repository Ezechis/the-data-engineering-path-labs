"""Count the rows for each currency in a file of exchange rates.

    python3 tally.py FILE
"""

import csv
import sys


def tally(path: str) -> dict[str, int]:
    """Return how many rows the file has for each currency."""
    counts = {}
    with open(path, encoding="utf-8", newline="") as file:
        for row in csv.DictReader(file):
            name = row["currency"]
            if name in counts:
                counts[name] = counts[name] + 1
            else:
                counts[name] = 1
    return counts


counts = tally(sys.argv[1])
for name in sorted(counts):
    print(f"{name:<16} {counts[name]}")
print(f"{'Total':<16} {sum(counts.values())}")
