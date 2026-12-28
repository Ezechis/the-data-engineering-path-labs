"""What does each kind of value become when it arrives in Python?"""

from decimal import Decimal

import duckdb

QUESTION = """
    SELECT t.trade_id, t.trade_date, t.quantity, t.price_ngn, o.placed_at, r.central,
           count(*) OVER () AS trades, avg(t.price_ngn) OVER () AS average, t.price_ngn > 100 AS dear
    FROM trades AS t
    LEFT JOIN orders AS o ON o.order_id = 'O-501'
    LEFT JOIN fx_rate AS r ON r.rate_date = t.trade_date AND r.currency = 'US DOLLAR'
    WHERE t.trade_id = 'T-1010'
"""

with duckdb.connect("brokerage.duckdb", read_only=True) as database:
    answer = database.execute(QUESTION)
    row = answer.fetchone()
    for column, value in zip(answer.description, row):
        print(f"{column[0]:<11}{str(column[1]):<15}{type(value).__name__:<10}{value}")



def attempt(words, work):
    """Do a sum, and print the answer or the refusal."""
    try:
        print(f"{words:<27}{work()}")
    except TypeError as error:
        print(f"{words:<27}TypeError: {error}")


price, rate = row[3], row[5]
print()
attempt("price * 0.0045", lambda: price * 0.0045)
attempt("price * Decimal('0.0045')", lambda: price * Decimal("0.0045"))
attempt("price / rate", lambda: price / rate)
