"""One row at a time, a handful at a time, or all at once: count the calls, and what lies in memory."""

import csv
import sys
import time


def answer(quantities: list[int], prices: list[int], days: list[str], at_a_time: int) -> tuple[int, int, int]:
    """Return what was traded in March (in kobo), how many calls it took, and the most values that lay in memory."""
    calls, most, total = 0, 0, 0

    def take(column: list, begin: int) -> list:
        """Bring the next few values of a column."""
        nonlocal calls
        calls += 1
        return column[begin:begin + at_a_time]

    def in_march(some_days: list[str]) -> list[bool]:
        """Look which of them count."""
        nonlocal calls
        calls += 1
        return [day >= "2026-03" for day in some_days]

    def add_up(some_quantities: list[int], some_prices: list[int], wanted: list[bool]) -> int:
        """Multiply and add those that count."""
        nonlocal calls
        calls += 1
        return sum(quantity * price for quantity, price, counts in zip(some_quantities, some_prices, wanted) if counts)

    for begin in range(0, len(days), at_a_time):
        some = take(quantities, begin), take(prices, begin), take(days, begin)
        most = max(most, sum(map(len, some)))
        total += add_up(some[0], some[1], in_march(some[2]))
    return total, calls, most


if __name__ == "__main__":
    with open("work/trades.csv", encoding="utf-8", newline="") as file:
        rows = [(int(row["quantity"]), int(row["price"].replace(".", "")), row["traded_on"]) for row in csv.DictReader(file)]
    columns = [list(column) for column in zip(*rows)]
    totals = set()
    for at_a_time in (1, 2_048, len(rows)):
        begin = time.perf_counter()
        total, calls, most = answer(*columns, at_a_time)
        took = f", {time.perf_counter() - begin:.2f} seconds" if "--time" in sys.argv else ""
        totals.add(total)
        print(f"{at_a_time:>7,} at a time: {calls:>9,} calls, {most:>7,} values in memory{took}")
    print("the same answer each time:", len(totals) == 1)
