"""Break it on purpose: ask DuckDB for folders and for an order at the same time, and look what comes out."""

import duckdb

MONTHS = "SELECT *, strftime(traded_on, '%Y-%m') AS month FROM 'work/lean.parquet'"


def in_order(files: str) -> bool:
    """Tell whether the clients stand in order in the files."""
    clients = duckdb.sql(f"SELECT filename, client_no FROM read_parquet('{files}', filename = true)").fetchall()
    return all(before[0] != after[0] or before[1] <= after[1] for before, after in zip(clients, clients[1:]))


if __name__ == "__main__":
    folders = "FORMAT parquet, PARTITION_BY (month), OVERWRITE"
    duckdb.sql(f"COPY ({MONTHS} ORDER BY client_no) TO 'work/broken' ({folders})")
    print("ORDER BY in the question, the files are in order:", in_order("work/broken/*/*.parquet"))
    duckdb.sql(f"COPY ({MONTHS}) TO 'work/mended' ({folders}, ORDER_BY (client_no))")
    print("ORDER_BY in the COPY, the files are in order:    ", in_order("work/mended/*/*.parquet"))
