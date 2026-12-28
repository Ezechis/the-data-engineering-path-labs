"""Ask one question twice, once in SQL and once in Python, and compare."""

import duckdb

connection = duckdb.connect()
with open("../ch05/setup.sql", encoding="utf-8") as file:
    connection.execute(file.read())

# In SQL: say what you want.
from_sql = connection.execute("""
    SELECT trade_id, client_no, quantity
    FROM trades
    WHERE symbol = 'DELTAFOODS'
      AND side = 'BUY'
      AND quantity >= 5000
""").fetchall()

# In Python: fetch every trade, and say how to look through them.
every_trade = connection.execute("""
    SELECT trade_id, client_no, symbol, side, quantity FROM trades
""").fetchall()

from_python = []
for trade_id, client_no, symbol, side, quantity in every_trade:
    if symbol == "DELTAFOODS" and side == "BUY" and quantity >= 5000:
        from_python.append((trade_id, client_no, quantity))

for trade in sorted(from_python):
    print(trade)

print("The two answers are the same:", sorted(from_sql) == sorted(from_python))
