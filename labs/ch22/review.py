"""Ask the eight questions of a folder on a few rows, and compare with answers worked out by hand.

    python3 review.py eight kind.sql
    python3 review.py eight nasty.sql
"""

import sys
from decimal import Decimal
from pathlib import Path

import duckdb

LAB = Path(__file__).resolve().parent
KOLA, OTHER_KOLA, HALIMA = "0000001", "0000002", "0000003"
BY_HAND = {
    "kind.sql": {
        "1_trades_per_client": [(KOLA, 1, "kola@example.com")],
        "2_not_a_bank": [("ALPHACEM",)],
        "3_rate_of_each_trade": [("T-1", Decimal(1450))],
        "4_shares_per_client": [("Kola Bello", 10)],
        "5_orders_in_january": [(1,)],
        "6_last_trade": [(KOLA, "T-1")],
        "7_average_rate": [(1450.0,)],
        "8_orders_per_client": [(KOLA, 1)],
    },
    "nasty.sql": {
        "1_trades_per_client": [(KOLA, 3, "bello@example.org"), (OTHER_KOLA, 1, None)],
        "2_not_a_bank": [("ALPHACEM",), ("GREENAGRO",)],
        "3_rate_of_each_trade": [("T-1", Decimal(1450)), ("T-2", None), ("T-3", None), ("T-4", Decimal(1450))],
        "4_shares_per_client": [("Kola Bello", 35), ("Kola Bello", 40)],
        "5_orders_in_january": [(2,)],
        "6_last_trade": [(KOLA, "T-3"), (OTHER_KOLA, "T-4")],
        "7_average_rate": [(1450.0,)],
        "8_orders_per_client": [(KOLA, 1), (OTHER_KOLA, 1), (HALIMA, 0)],
    },
}


def answers(folder, rows):
    """Return what each question of the folder answers, on the brokerage's tables with these rows."""
    database = duckdb.connect()
    for name in ("tables.sql", rows):
        database.execute((LAB / name).read_text(encoding="utf-8"))
    return {path.stem: database.execute(path.read_text(encoding="utf-8")).fetchall()
            for path in sorted((LAB / folder).glob("*.sql"))}


def plain(answer):
    """Write an answer in a form that people can read."""
    return "; ".join(" ".join("blank" if value is None else f"{value:g}" if isinstance(value, (float, Decimal)) else str(value)
                              for value in row) for row in answer)


def main():
    """Print each question whose answer is wrong, and how many are right."""
    folder, rows = sys.argv[1:]
    got, right = answers(folder, rows), BY_HAND[rows]
    for name, answer in got.items():
        if answer != right[name]:
            print(f"{name}\n    by hand: {plain(right[name])}\n    it says: {plain(answer)}")
    print(f"{sum(got[name] == right[name] for name in got)} of {len(got)} are right")


if __name__ == "__main__":
    main()
