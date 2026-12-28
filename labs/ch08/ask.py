"""Ask Chapter 5's questions from Python, and check how many rows come back."""

import sys

import duckdb

# Each line has a name, a question, and the number of rows Chapter 5 found.
QUESTIONS = [
    ("Every trade",
     "SELECT trade_id FROM trades", 24),
    ("Trades in DELTAFOODS",
     "SELECT trade_id FROM trades WHERE symbol = 'DELTAFOODS'", 9),
    ("Large purchases of DELTAFOODS",
     """SELECT trade_id FROM trades
        WHERE symbol = 'DELTAFOODS' AND side = 'BUY' AND quantity >= 5000""", 6),
    ("Clients to call",
     """SELECT DISTINCT client_no FROM trades
        WHERE symbol = 'DELTAFOODS' AND side = 'BUY' AND quantity >= 5000""", 4),
]

connection = duckdb.connect()
with open("../ch05/setup.sql", encoding="utf-8") as file:
    connection.execute(file.read())

wrong = 0
for name, question, expected in QUESTIONS:
    rows = connection.execute(question).fetchall()
    if len(rows) == expected:
        verdict = "agrees"
    else:
        verdict = f"WRONG, expected {expected}"
        wrong = wrong + 1
    print(f"{name:<30} {len(rows):>3}  {verdict}")

if wrong > 0:
    sys.exit(1)
