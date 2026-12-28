"""Spoil each repaired question a little, and see whether the rows notice.

    python3 spoil.py
    python3 spoil.py answers/midnight.sql       with one more row

A test that passes for a spoilt question is not much of a test.
"""

import sys
from pathlib import Path

import duckdb

CHANGES = [
    ("2_not_a_bank", "IS DISTINCT FROM", "<>"),
    ("3_rate_of_each_trade", "LEFT JOIN", "JOIN"),
    ("3_rate_of_each_trade", " AND r.currency = 'US DOLLAR'", ""),
    ("5_orders_in_january", "< '2026-02-01'", "<= '2026-02-01'"),
    ("6_last_trade", ", trade_id DESC", ""),
    ("8_orders_per_client", "LEFT JOIN", "JOIN"),
]


def main():
    """Print one line for each change."""
    for name, old, new in CHANGES:
        question = Path(f"answers/eight/{name}.sql").read_text(encoding="utf-8")
        assert old in question, f"{name} has no {old}"
        database = duckdb.connect()
        for file in ("tables.sql", "nasty.sql", *sys.argv[1:]):
            database.execute(Path(file).read_text(encoding="utf-8"))
        repaired, spoilt = (database.execute(text).fetchall() for text in (question, question.replace(old, new)))
        print(f"{'NOT NOTICED' if spoilt == repaired else 'noticed':<13}{name}: {old.strip()} -> {new.strip() or '(nothing)'}")


if __name__ == "__main__":
    main()
