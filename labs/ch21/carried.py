"""How many rows does Python have to carry, to add up half a million trades?"""

import time

import duckdb

database = duckdb.connect()
database.execute("""CREATE TABLE trades AS
    SELECT ['ALPHACEM', 'BETAOIL', 'CHIBANK', 'DELTAFOODS'][n % 4 + 1] AS symbol, CAST(n % 900 + 100 AS INTEGER) AS quantity
    FROM range(500000) AS numbers(n)""")


def python_adds():
    """Fetch every row, and add up in Python."""
    rows = database.execute("SELECT symbol, quantity FROM trades").fetchall()
    totals = {}
    for symbol, quantity in rows:
        totals[symbol] = totals.get(symbol, 0) + quantity
    return len(rows), totals


def database_adds():
    """Let the database add up, and fetch the totals."""
    rows = database.execute("SELECT symbol, sum(quantity) FROM trades GROUP BY symbol").fetchall()
    return len(rows), dict(rows)


answers = []
for way in (python_adds, database_adds):
    start = time.perf_counter()
    carried, totals = way()
    print(f"{way.__name__:<15}{carried:8,} rows carried{time.perf_counter() - start:7.2f} seconds")
    answers.append(totals)
print("the same totals:", answers[0] == answers[1])
