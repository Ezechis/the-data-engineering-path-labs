"""Work out the average central rate for one currency.

    python3 average.py data/cbn_sample.csv "US DOLLAR"
"""

import csv
import sys


def read_rows(path: str) -> list[dict[str, str]]:
    """Read a CSV file. Each row becomes a dictionary, keyed by the headings."""
    with open(path, encoding="utf-8", newline="") as file:
        return list(csv.DictReader(file))


def average(numbers: list[float]) -> float:
    """Add the numbers up, and divide by how many there are."""
    return sum(numbers) / len(numbers)


path = sys.argv[1]
wanted = sys.argv[2]

rates = []
for row in read_rows(path):
    if row["currency"] == wanted:
        rates.append(float(row["central"]))

print(f"{wanted}: {len(rates)} rates, average {average(rates):.2f} naira")
