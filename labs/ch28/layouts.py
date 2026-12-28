"""Lay the same trades down in five ways, and count what four questions must read from each.

    python3 layouts.py            write the five, and print the table
    python3 layouts.py --weighed  multiply by how often each question is asked in a month
"""

import sys
from pathlib import Path

import duckdb

TRADES = "work/lean.parquet"
# The last squeeze is left out, because it differs by a few bytes from one operating system to another.
BLOCK = "ROW_GROUP_SIZE 20480, PARQUET_VERSION v2, COMPRESSION uncompressed"
# The name: is there a folder for each month, and in which order are the rows?
LAYOUTS = {
    "one file, by time": (False, "trade_no"),
    "one file, by share": (False, "symbol, trade_no"),
    "one file, by client": (False, "client_no, trade_no"),
    "months, by share": (True, "symbol, trade_no"),
    "months, by client": (True, "client_no, trade_no"),
}
# The name: the column to look at, from and to, which columns are needed, and how often it is asked in a month.
QUESTIONS = {
    "March's report": ("traded_on", "2026-03-01", "2026-03-31", ("symbol", "quantity", "price"), 1),
    "one day": ("traded_on", "2026-03-31", "2026-03-31", ("symbol", "quantity", "price"), 400),
    "one share": ("symbol", "EKOPOWER", "EKOPOWER", ("traded_on", "quantity"), 60),
    "one client": ("client_no", "0001329", "0001329", ("traded_on", "symbol", "side", "quantity", "price"), 6_000),
}


def place(layout: str) -> Path:
    """Return the folder of a layout."""
    return Path("work/layouts") / layout.replace(",", "").replace(" ", "-")


def write(layout: str) -> None:
    """Write the trades in one of the five ways."""
    by_month, order = LAYOUTS[layout]
    place(layout).mkdir(parents=True, exist_ok=True)
    if by_month:
        duckdb.sql(f"COPY (SELECT *, strftime(traded_on, '%Y-%m') AS month FROM '{TRADES}') TO '{place(layout)}' "
                   f"(FORMAT parquet, PARTITION_BY (month), ORDER_BY ({order}), OVERWRITE, {BLOCK})")
    else:
        duckdb.sql(f"COPY (FROM '{TRADES}' ORDER BY {order}) TO '{place(layout)}/all.parquet' ({BLOCK})")


def blocks(layout: str) -> list[dict]:
    """Return what the files say about their blocks: for each column its size, its smallest and its largest value."""
    found: dict = {}
    for file, block, column, size, smallest, largest in duckdb.sql(
            "SELECT file_name, row_group_id, path_in_schema, total_compressed_size, stats_min_value, stats_max_value "
            f"FROM parquet_metadata('{place(layout)}/**/*.parquet')").fetchall():
        found.setdefault((file, block), {})[column] = size, smallest, largest
    return list(found.values())


def needed(layout: str, question: str) -> tuple[int, int, int]:
    """Return how many blocks a question must open, how many there are, and the bytes of the columns in them."""
    asked, first, last, columns, _ = QUESTIONS[question]
    every = blocks(layout)
    opened = [block for block in every if block[asked][1] <= last and first <= block[asked][2]]
    return len(opened), len(every), sum(block[column][0] for block in opened for column in {asked, *columns})


def answer(layout: str, question: str) -> list[tuple]:
    """Return the answer itself: the trades, the shares and the naira."""
    asked, first, last, _, _ = QUESTIONS[question]
    return duckdb.sql(f"SELECT count(*), sum(quantity), sum(quantity * price) FROM '{place(layout)}/**/*.parquet' "
                      f"WHERE {asked} BETWEEN '{first}' AND '{last}'").fetchall()


def main() -> None:
    """Write the layouts, ask, and print the table."""
    weighed = "--weighed" in sys.argv
    head = "megabytes in a month" if weighed else "blocks, kilobytes"
    print(f"{head:<20}" + "".join(f"{name:>15}" for name in QUESTIONS) + ("  together" if weighed else ""))
    for layout in LAYOUTS:
        if not weighed:
            write(layout)
        found = [needed(layout, question) for question in QUESTIONS]
        if weighed:
            read = [size * QUESTIONS[question][4] / 1e6 for (_, _, size), question in zip(found, QUESTIONS)]
            print(f"{layout:<20}" + "".join(f"{size:>15,.0f}" for size in read) + f"{sum(read):>10,.0f}")
        else:
            print(f"{layout:<20}" + "".join(f"{f'{opened}/{every}':>9}{size / 1000:>6,.0f}" for opened, every, size in found))
    same = all(len({tuple(answer(layout, question)) for layout in LAYOUTS}) == 1 for question in QUESTIONS)
    print("every layout gives the same answers:", same)


if __name__ == "__main__":
    main()
