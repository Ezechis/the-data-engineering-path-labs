"""Read a sheet that was laid out for people, and make one line of each figure.

    python3 read_sheet.py data/prices_sheet.csv
"""

import csv
import re
import sys
from decimal import Decimal

FIGURE = re.compile(r"(-?\d+\.\d)(\*?)")


def filled_to_the_right(cells):
    """Repeat each heading over the empty cells beside it, as the eye does."""
    heading, filled = "", []
    for cell in cells:
        heading = cell or heading
        filled.append(heading)
    return filled


def figures(rows):
    """Return (region, item, month, figure, is_final) for each figure of the table."""
    top = next((n for n, row in enumerate(rows) if row and row[0] == "Item"), None)
    if not top:
        raise ValueError("no line begins with 'Item', so where does the table start?")
    regions, months = filled_to_the_right(rows[top - 1][1:]), rows[top][1:]
    found = []
    for number, (item, *cells) in enumerate(rows[top + 1:], start=top + 2):
        if not any(cells):  # the empty line under the table
            break
        for region, month, cell in zip(regions, months, cells, strict=True):
            fits = FIGURE.fullmatch(cell)
            if not fits:
                raise ValueError(f"line {number}, {region}, {month}: {cell!r} is not a figure")
            found.append((region, item, month, Decimal(fits[1]), not fits[2]))
    return found


def main():
    """Print the lines, or say why there are none."""
    with open(sys.argv[1], encoding="utf-8", newline="") as file:
        rows = list(csv.reader(file))
    try:
        found = figures(rows)
    except ValueError as error:
        print(f"REFUSED: {error}")
        return 1
    print("region,item,month,change,is_final")
    for line in found:
        print(*line, sep=",")
    return 0


if __name__ == "__main__":
    sys.exit(main())
