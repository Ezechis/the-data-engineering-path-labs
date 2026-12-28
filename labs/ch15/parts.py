"""Do the parts make the whole? Group the same trades in several ways, and add each one up."""

from decimal import Decimal

import duckdb

MONEY = "sum(quantity * price_ngn)"


def whole(database: duckdb.DuckDBPyConnection) -> Decimal:
    """Return what all the trades were worth, in naira."""
    return database.execute(f"SELECT {MONEY} FROM trades").fetchone()[0]


def total_of_parts(database: duckdb.DuckDBPyConnection, column: str) -> Decimal:
    """Make a group for each value of a column, and add up the totals of the groups."""
    groups = database.execute(f"SELECT {column}, {MONEY} FROM trades GROUP BY {column}").fetchall()
    return sum((money for _, money in groups), Decimal(0))


if __name__ == "__main__":
    brokerage = duckdb.connect("brokerage.duckdb", read_only=True)
    print("whole:", whole(brokerage))
    for name in ["trade_date", "client_no", "symbol", "side"]:
        print(f"by {name}:", total_of_parts(brokerage, name))
