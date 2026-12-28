"""Work out the averages of the last five rates in plain Python, and compare them with DuckDB's."""

import duckdb

RATES = "SELECT rate_date, central FROM fx_rate WHERE currency = 'US DOLLAR' ORDER BY rate_date"
AVERAGES = """
    SELECT rate_date, avg(central) OVER (ORDER BY rate_date ROWS BETWEEN 4 PRECEDING AND CURRENT ROW)
    FROM fx_rate WHERE currency = 'US DOLLAR' ORDER BY rate_date
"""


def last_five(rates: list[float]) -> list[float]:
    """Return, for each rate, the average of it and up to four before it."""
    averages = []
    for number in range(len(rates)):
        window = rates[max(0, number - 4) : number + 1]
        averages.append(sum(window) / len(window))
    return averages


if __name__ == "__main__":
    brokerage = duckdb.connect("brokerage.duckdb", read_only=True)
    by_hand = last_five([float(central) for _, central in brokerage.execute(RATES).fetchall()])
    by_database = [average for _, average in brokerage.execute(AVERAGES).fetchall()]
    largest = max(abs(a - b) for a, b in zip(by_hand, by_database, strict=True))
    print(f"{len(by_hand)} days. Largest difference: {largest:.6f}")
