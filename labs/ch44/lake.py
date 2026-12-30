"""What all programs of this lab need: open the register, and write one line into it, with a name and a reason."""

from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path

import duckdb

HERE = Path(__file__).parent
TYPES = "types = {'client': 'VARCHAR', 'naira': 'DECIMAL(18,2)'}"
COLUMNS = "trade INTEGER, day DATE, branch VARCHAR, client VARCHAR, company VARCHAR, quantity INTEGER, naira DECIMAL(18,2)"


def open_lake() -> duckdb.DuckDBPyConnection:
    """Open the register that lies in the folder where we are."""
    con = duckdb.connect()
    con.execute((HERE / "open.sql").read_text(encoding="utf-8"))
    return con


@contextmanager
def one_line(con: duckdb.DuckDBPyConnection, who: str, why: str) -> Iterator[None]:
    """Everything inside becomes one new line in the register, or nothing does."""
    con.execute("BEGIN")
    try:
        yield
        con.execute("CALL firm.set_commit_message(?, ?)", [who, why])
        con.execute("COMMIT")
    except BaseException:
        con.execute("ROLLBACK")
        raise


def newest(con: duckdb.DuckDBPyConnection) -> int:
    """Return the number of the last line."""
    return con.execute("SELECT max(snapshot_id) FROM firm.snapshots()").fetchone()[0]


def renamed(con: duckdb.DuckDBPyConnection) -> int:
    """Return the version from which on the column has its better name. A very large number, if it has none yet."""
    [(version,)] = con.execute("SELECT coalesce(min(begin_snapshot), 1000000) FROM __ducklake_metadata_firm.ducklake_column WHERE column_name = 'naira_paid'").fetchall()
    return version


def fingerprint(con: duckdb.DuckDBPyConnection, version: int | None = None) -> tuple:
    """Return a short sign for the whole content of the table. The order of the rows does not matter, nor in which paper they lie."""
    then = "" if version is None else f"AT (VERSION => {version})"
    row = "trade, day, branch, client, company, quantity, COLUMNS('^naira')"
    return con.execute(f"SELECT count(*), sum(hash({row})) FROM trades {then}").fetchone()


def month_ends(con: duckdb.DuckDBPyConnection) -> dict[str, int]:
    """Return {month: its version}."""
    return dict(con.execute("FROM month_ends ORDER BY month").fetchall())


def papers(con: duckdb.DuckDBPyConnection, version: int | None = None) -> set[str]:
    """Return the names of the papers that a version needs, of all tables, with the lists of what was struck out."""
    needed = set()
    for table in ("trades", "month_ends", "clients"):
        try:
            then = "" if version is None else f", snapshot_version => {version}"
            rows = con.execute(f"SELECT data_file, delete_file FROM ducklake_list_files('firm', '{table}'{then})").fetchall()
        except duckdb.Error:
            continue                # the table did not exist yet in this version
        needed |= {Path(name).name for row in rows for name in row if name}
    return needed


def lying_there() -> dict[str, int]:
    """Return {paper: its size}, for everything in files/."""
    return {file.name: file.stat().st_size for file in Path("files").rglob("*.parquet")}
