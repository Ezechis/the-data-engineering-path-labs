"""Put the tables of share/ into a depot, each with a stock book, and read them as the branch in Kano would.

    python src/publish.py                 bring what is new
    python src/publish.py read rates      what is in the table now?
"""

import sys
from datetime import date
from hashlib import sha256
from pathlib import Path

import duckdb
from stock_book import Table
from visitor import Visitor

BUCKET = "naija-share"


def publish(depot: Visitor, file: Path) -> int | None:
    """Make this file the whole table. Return the new page, or None if the table has it already."""
    table, body = Table(depot, file.stem), file.read_bytes()
    # A file is named after its fingerprint. The same content has the same name, and no name is ever used twice.
    name = f"{file.stem}/data/{sha256(body).hexdigest()[:12]}.parquet"
    now = table.files()
    if now == [name]:
        return None
    depot.put(name, body)
    return table.change([name], now, f"made on {date.today()}")


def read(depot: Visitor, name: str, into: Path) -> list[str]:
    """Fetch the files that belong to a table now, and return where they are."""
    into.mkdir(parents=True, exist_ok=True)
    here = []
    for file in Table(depot, name).files():
        (into / Path(file).name).write_bytes(depot.get(file))
        here.append((into / Path(file).name).as_posix())
    return here


if __name__ == "__main__":
    depot = Visitor(BUCKET)
    if sys.argv[1:2] == ["read"]:
        files = read(depot, sys.argv[2], Path("work/from_depot"))
        [(rows,)] = duckdb.sql(f"SELECT count(*) FROM read_parquet({files})").fetchall()
        print(f"{sys.argv[2]}: page {Table(depot, sys.argv[2]).newest()}, {len(files)} file, {rows:,} rows")
    else:
        for file in sorted(Path("share").glob("*.parquet")):
            page = publish(depot, file)
            print(f"{file.stem:<10}", "as before" if page is None else f"page {page}")
