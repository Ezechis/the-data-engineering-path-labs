"""Does a join keep every trade, once? Count the lines and add up the money, before and after."""

import duckdb

TRADES = "trades AS t"
JOINS = {
    "to an e-mail address": "JOIN client_emails AS e ON e.client_no = t.client_no",
    "to a rate, by the day": "LEFT JOIN fx_rate AS r ON r.rate_date = t.trade_date",
    "to a rate, by day and currency":
        "LEFT JOIN fx_rate AS r ON r.rate_date = t.trade_date AND r.currency = 'US DOLLAR'",
}


def lines_and_money(database: duckdb.DuckDBPyConnection, source: str) -> tuple:
    """Return how many lines there are, and what they are worth in naira."""
    question = f"SELECT count(*), sum(t.quantity * t.price_ngn) FROM {source}"
    return database.execute(question).fetchone()


def keeps_every_trade(database: duckdb.DuckDBPyConnection, join: str) -> bool:
    """Say whether both numbers are the same after the join."""
    return lines_and_money(database, TRADES) == lines_and_money(database, f"{TRADES} {join}")


if __name__ == "__main__":
    brokerage = duckdb.connect("brokerage.duckdb", read_only=True)
    print("before:", *lines_and_money(brokerage, TRADES))
    for name, join in JOINS.items():
        result = "the same" if keeps_every_trade(brokerage, join) else "DIFFERENT"
        print(f"{name}:", *lines_and_money(brokerage, f"{TRADES} {join}"), result)
