"""Do to a CSV file what a spreadsheet may do when you open it and save it: take figures for a number.

    python3 spreadsheet.py data/accounts_2026-03-02.csv work/saved_again.csv
"""

import csv
import sys
from pathlib import Path


def as_a_number(cell: str) -> str:
    """Return a whole number without the zeros in front of it, and everything else as it is."""
    return str(int(cell)) if cell.isdigit() else cell


def main(opened: str, saved: str) -> None:
    """Open one file, and save it as another."""
    with open(opened, encoding="utf-8", newline="") as file:
        rows = [[as_a_number(cell) for cell in row] for row in csv.reader(file)]
    Path(saved).parent.mkdir(exist_ok=True)
    with open(saved, "w", encoding="utf-8", newline="") as file:
        csv.writer(file, lineterminator="\n").writerows(rows)


if __name__ == "__main__":
    main(*sys.argv[1:])
