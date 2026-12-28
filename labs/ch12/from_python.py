"""The same database, asked from Python."""

import duckdb

connection = duckdb.connect("brokerage.duckdb")

rows = connection.execute("""
    SELECT t.trade_id, t.price_ngn, c.name
    FROM trades AS t
    JOIN clients AS c ON c.client_no = t.client_no
    WHERE t.trade_date = '2026-01-22'
    ORDER BY t.trade_id
""").fetchall()
for row in rows:
    print(row)

blank = connection.execute("SELECT sector FROM securities WHERE symbol = 'GREENAGRO'").fetchone()
print(blank)

try:
    connection.execute("INSERT INTO clients VALUES ('0013350', 'Bola Ade', 'Lagos', 1)")
except duckdb.ConstraintException as error:
    print("Refused:", error)
