"""Fetch a long answer in pieces, and look at how much memory Python needs."""

import tracemalloc

import duckdb

QUESTION = "SELECT 'T-' || n AS trade_id, n % 900 + 100 AS quantity FROM range(300000) AS numbers(n)"


def all_at_once(answer):
    """Fetch everything, and then add up."""
    return sum(quantity for _, quantity in answer.fetchall())


def in_pieces(answer):
    """Fetch 1,000 rows at a time."""
    total = 0
    while rows := answer.fetchmany(1000):
        total += sum(quantity for _, quantity in rows)
    return total


for way in (all_at_once, in_pieces):
    tracemalloc.start()
    total = way(duckdb.connect().execute(QUESTION))
    most = tracemalloc.get_traced_memory()[1]
    tracemalloc.stop()
    print(f"{way.__name__:<13}{total:,}, and it needed {'more' if most > 10_000_000 else 'less'} than 10 megabytes")
