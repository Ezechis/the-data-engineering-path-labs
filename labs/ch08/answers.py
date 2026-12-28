"""One way to answer section 8.10. Try your own first."""

import csv


def to_naira(dollars: float, rate: float) -> float:
    """1. What a number of dollars costs in naira, at this rate."""
    return dollars * rate


def is_large(quantity: int) -> bool:
    """2. True if a trade is for at least 5,000 shares."""
    return quantity >= 5000


def how_many_currencies(rows: list[dict[str, str]]) -> int:
    """3. How many different currencies there are in the rows."""
    names = set()
    for row in rows:
        names.add(row["currency"])
    return len(names)


def dearest(rows: list[dict[str, str]]) -> str:
    """4. The currency that costs the most naira, by its central rate."""
    best_name = ""
    best_rate = 0.0
    for row in rows:
        rate = float(row["central"])
        if rate > best_rate:
            best_name = row["currency"]
            best_rate = rate
    return best_name


def tally(path: str) -> dict[str, int]:
    """5. How many rows a file of rates has for each currency."""
    counts = {}
    with open(path, encoding="utf-8", newline="") as file:
        for row in csv.DictReader(file):
            name = row["currency"]
            if name in counts:
                counts[name] = counts[name] + 1
            else:
                counts[name] = 1
    return counts
