"""Write the same trades down twice, row by row and column by column, and count what two questions have to read."""

import csv
from decimal import Decimal
from pathlib import Path

ROWS, COLUMNS = Path("work/rows.txt"), Path("work/columns")


class Reader:
    """Reads files, and remembers how many it opened and how many bytes it read."""

    def __init__(self):
        self.files = self.bytes = 0

    def lines(self, path: Path) -> list[str]:
        """Return all the lines of a file."""
        text = path.read_text(encoding="utf-8")
        self.files, self.bytes = self.files + 1, self.bytes + len(text.encode())
        return text.splitlines()


def write_both(rows: list[dict]) -> None:
    """Write one file with whole rows, and a folder with one file for each column."""
    COLUMNS.mkdir(parents=True, exist_ok=True)
    ROWS.write_text("".join("\t".join(row.values()) + "\n" for row in rows), encoding="utf-8", newline="")
    for name in rows[0]:
        (COLUMNS / f"{name}.txt").write_text("".join(row[name] + "\n" for row in rows), encoding="utf-8", newline="")


def report(days, symbols, quantities, prices) -> dict[str, Decimal]:
    """Return what was traded in March, for each share."""
    total: dict[str, Decimal] = {}
    for day, symbol, quantity, price in zip(days, symbols, quantities, prices):
        if day >= "2026-03":
            total[symbol] = total.get(symbol, Decimal(0)) + int(quantity) * Decimal(price)
    return total


def report_by_row(reader: Reader) -> dict[str, Decimal]:
    """Read every row, and use four of its ten values."""
    rows = [line.split("\t") for line in reader.lines(ROWS)]
    return report(*([row[place] for row in rows] for place in (1, 3, 5, 6)))


def report_by_column(reader: Reader) -> dict[str, Decimal]:
    """Read four files."""
    return report(*(reader.lines(COLUMNS / f"{name}.txt") for name in ("traded_on", "symbol", "quantity", "price")))


if __name__ == "__main__":
    with open("work/trades.csv", encoding="utf-8", newline="") as file:
        write_both(list(csv.DictReader(file)))
    by_row, by_column = Reader(), Reader()
    same = report_by_row(by_row) == report_by_column(by_column)
    print("The month's report")
    print(f"  row by row:       {by_row.files} file,  {by_row.bytes:>10,} bytes read")
    print(f"  column by column: {by_column.files} files, {by_column.bytes:>10,} bytes read")
    print("  the same answer:", same)
    print("One trade, with everything")
    print("  row by row:        1 place to go to")
    print(f"  column by column: {len(list(COLUMNS.iterdir()))} places to go to")
