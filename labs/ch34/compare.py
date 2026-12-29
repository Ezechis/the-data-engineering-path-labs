"""Lay two tables of trades side by side, and say where they differ.

    python compare.py                         ours, trades.duckdb, against the office's
    python compare.py OURS THEIRS             any two databases that have a table `trades`
"""

import sys

import duckdb

DIFFERENT = """
    SELECT trade_id FROM ours.trades AS a JOIN theirs.trades AS b USING (trade_id)
    WHERE (a.trade_date, a.client_no, a.symbol, a.side, a.quantity, a.price_ngn, a.branch_code)
          IS DISTINCT FROM (b.trade_date, b.client_no, b.symbol, b.side, b.quantity, b.price_ngn, b.branch_code)"""
QUESTIONS = {
    "only they have": "SELECT trade_id FROM theirs.trades EXCEPT SELECT trade_id FROM ours.trades",
    "only we have": "SELECT trade_id FROM ours.trades EXCEPT SELECT trade_id FROM theirs.trades",
    "both have, and not the same": DIFFERENT,
}


def compare(database) -> dict[str, list[str]]:
    """Return the numbers of the trades for each kind of difference."""
    return {words: [number for number, in database.execute(f"{question} ORDER BY trade_id").fetchall()]
            for words, question in QUESTIONS.items()}


def main(ours: str = "trades.duckdb", theirs: str = "office.duckdb") -> int:
    """Print both totals and every difference. The exit code is 1 if there is one."""
    with duckdb.connect() as database:
        for name, file in (("ours", ours), ("theirs", theirs)):
            database.execute(f"ATTACH '{file}' AS {name} (READ_ONLY)")
            rows, naira = database.execute(f"SELECT count(*), sum(quantity * price_ngn) FROM {name}.trades").fetchone()
            print(f"{name:<8}{rows} trades  {naira:>16,.2f} naira")
        found = compare(database)
    for words, numbers in found.items():
        print(f"{words}: {', '.join(numbers) or 'none'}")
    return 1 if any(found.values()) else 0


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:]))
