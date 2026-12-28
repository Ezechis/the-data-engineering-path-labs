"""Call the register: how many rows does a condition keep, turn away, and leave undecided?"""

import duckdb

ORDERS = "orders AS o JOIN securities AS s ON s.symbol = o.symbol"


def roll_call(database: duckdb.DuckDBPyConnection, source: str, condition: str) -> dict[str, int]:
    """Count the three answers that a condition can give.

    Args:
        database: Where the tables are.
        source: What stands after FROM.
        condition: What would stand after WHERE. Write it yourself; never take it from a stranger.
    """
    def count(words: str) -> int:
        return database.execute(f"SELECT count(*) FROM {source} WHERE {words}").fetchone()[0]

    return {
        "yes": count(condition),
        "no": count(f"NOT ({condition})"),
        "cannot say": count(f"({condition}) IS NULL"),
        "all": count("true"),
    }


if __name__ == "__main__":
    brokerage = duckdb.connect("brokerage.duckdb", read_only=True)
    for question in ["s.sector = 'Financial services'", "o.limit_ngn > 60", "o.quantity > 1000"]:
        print(question, roll_call(brokerage, ORDERS, question))
