"""Read price lists. What can be read goes into prices.csv, and the rest into refused.csv, with the reason.

    python3 read_prices.py FOLDER LIST [LIST ...]
"""

import csv
import sys
from datetime import datetime
from decimal import Decimal
from pathlib import Path

from amounts import read_amount

# The reading rules of this source. A person found them out, and wrote them down.
CODE_BOOK = "utf-8"
DAY = "%d/%m/%Y"
DECIMAL_MARK = "."
HEADINGS = ["Symbol", "Previous", "Close", "Change %", "Volume", "Value (₦'000)"]
VALUE_TIMES = 1000  # because the heading says ₦'000

PRICES = ["day", "symbol", "previous", "close", "change_percent", "volume", "value_ngn"]
REFUSED = ["list", "line", "symbol", "why"]


def read_line(cells):
    """Return the five figures of one line. Refuse a line that does not make sense."""
    if len(cells) != len(HEADINGS):
        raise ValueError(f"{len(cells)} cells, and there should be {len(HEADINGS)}")
    previous, close, change, volume, value = (read_amount(cell, DECIMAL_MARK) for cell in cells[1:])
    if previous is None:
        raise ValueError("no previous price")
    if (close, change, volume, value) == (None, None, None, None):
        return previous, None, None, 0, 0  # not traded: no price, and no shares
    if None in (close, change, volume, value):
        raise ValueError("a dash beside a figure")
    if abs((close / previous - 1) * 100 - change) > Decimal("0.01"):
        raise ValueError(f"from {previous} to {close} is not {change} per cent")
    return previous, close, change, volume, value * VALUE_TIMES


def read_list(path):
    """Return the lines of one list that can be read, and those that cannot."""
    with open(path, encoding=CODE_BOOK, newline="") as file:
        title, headings, *lines = csv.reader(file)
    day = datetime.strptime(title[1], DAY).date()
    if not path.stem.endswith(day.isoformat()):
        raise ValueError(f"the title says {day}")
    if headings != HEADINGS:
        raise ValueError(f"the headings are {headings}")
    good, refused = [], []
    for number, cells in enumerate(lines, start=3):
        symbol = cells[0] if cells else ""
        try:
            good.append([day, symbol, *read_line(cells)])
        except ValueError as problem:
            refused.append([path.name, number, symbol, problem])
    return good, refused


def save(path, headings, rows):
    """Write one CSV file."""
    with open(path, "w", encoding="utf-8", newline="") as file:
        out = csv.writer(file, lineterminator="\n")
        out.writerow(headings)
        out.writerows(rows)


def main(folder, *lists):
    """Read all the lists. The exit code is 1 if a whole list could not be read."""
    good, refused = [], []
    for path in map(Path, lists):
        try:
            more_good, more_refused = read_list(path)
        except ValueError as problem:
            print(f"ERROR: {path.name}: {problem}", file=sys.stderr)
            return 1
        good += more_good
        refused += more_refused
    Path(folder).mkdir(exist_ok=True)
    save(Path(folder) / "prices.csv", PRICES, good)
    save(Path(folder) / "refused.csv", REFUSED, refused)
    print(f"lists: {len(lists)}, lines: {len(good) + len(refused)}, accepted: {len(good)}, refused: {len(refused)}")
    for name, number, symbol, why in refused:
        print(f"  {name}, line {number}, {symbol}: {why}")
    return 0


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:]))
