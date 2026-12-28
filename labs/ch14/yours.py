"""Look at the report that you have written, on seven rows that are here to catch mistakes.

    python yours.py ~/naija-markets/mine/who_bought_what.sql

One line for each trade: trade_id, the client's name, the company's name, and its worth in naira.
The smallest trade_id comes first. Your own database is not touched. This one is in memory.
"""

import sys
from collections import Counter
from decimal import Decimal
from pathlib import Path

import duckdb

LAB = Path(__file__).resolve().parent
ROWS = """
INSERT INTO clients VALUES
    ('0000001', 'Kola Bello', 'Ibadan', 3), ('0000002', 'Kola Bello', 'Abuja', 2), ('0000003', 'Halima Yusuf', 'Enugu', 2);
INSERT INTO securities VALUES
    ('ALPHACEM', 'Alpha Cement Plc', NULL), ('CHIBANK', 'Chi Bank Plc', NULL), ('GREENAGRO', 'Green Agro Plc', NULL);
INSERT INTO trades VALUES
    ('T-3', '2026-01-20', '0000001', 'CHIBANK', 'SELL', 20, 50.25), ('T-1', '2026-01-19', '0000001', 'ALPHACEM', 'BUY', 10, 100.00),
    ('T-4', '2026-01-20', '0000002', 'CHIBANK', 'BUY', 20, 50.25), ('T-2', '2026-01-19', '0000002', 'CHIBANK', 'BUY', 40, 50.00);
"""
BY_HAND = [
    ("T-1", "Kola Bello", "Alpha Cement Plc", Decimal("1000.00")),
    ("T-2", "Kola Bello", "Chi Bank Plc", Decimal("2000.00")),
    ("T-3", "Kola Bello", "Chi Bank Plc", Decimal("1005.00")),
    ("T-4", "Kola Bello", "Chi Bank Plc", Decimal("1005.00")),
]
COLUMNS = ["the trade_id", "the client's name", "the company's name", "the worth in naira"]


def ask(question: str) -> list[tuple]:
    """Return what the question answers on the seven rows, with every number as an exact decimal."""
    database = duckdb.connect()
    database.execute((LAB / "tables.sql").read_text(encoding="utf-8") + ROWS)
    lines = database.execute(question).fetchall()
    return [tuple(Decimal(str(value)) if isinstance(value, (int, float, Decimal)) else value for value in line)
            for line in lines]


def fault(lines: list[tuple]) -> str:
    """Return the first thing that is wrong with the answer, or nothing."""
    if lines and len(lines[0]) != len(COLUMNS):
        return f"your lines have {len(lines[0])} columns, and these {len(COLUMNS)} are wanted: {', '.join(COLUMNS)}"
    times = Counter(line[0] for line in lines)
    if None in times:
        return f"there is a line without a trade: {next(line for line in lines if line[0] is None)}. Which table do you begin with?"
    for trade, *_ in BY_HAND:
        if times[trade] == 0:
            return f"{trade} is not there. Which JOIN has lost it?"
        if times[trade] > 1:
            return f"{trade} is there {times[trade]} times. Which JOIN finds more than one row for a trade? Look at its ON"
    if strangers := sorted(str(trade) for trade in times if trade not in [line[0] for line in BY_HAND]):
        return f"the first column should be the trade_id, and this is in it: {strangers[0]}"
    for right, line in zip(BY_HAND, sorted(lines)):
        for name, wanted, got in zip(COLUMNS, right, line):
            if got != wanted:
                return f"in {right[0]}, {name} should be {wanted}, and it is {got}"
    return "" if lines == BY_HAND else "every line is right, and they are in the wrong order. Say ORDER BY"


def main(file: str) -> int:
    """Say whether the report works. The exit code is 1 if it does not."""
    path = Path(file).expanduser()
    if not path.is_file():
        print(f"There is no file {file}")
        return 1
    try:
        found = fault(ask(path.read_text(encoding="utf-8")))
    except duckdb.Error as problem:
        found = f"DuckDB refuses it. {str(problem).strip()}"
    print(f"{path.name}: NOT YET. {found}" if found else f"{path.name} works. Each of the {len(BY_HAND)} trades is there once")
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:]) if len(sys.argv) == 2 else __doc__)
