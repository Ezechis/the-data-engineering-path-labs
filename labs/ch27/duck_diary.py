"""Look at DuckDB's own diary, the file whose name ends in .wal, and cut it off."""

import shutil
from pathlib import Path

import duckdb

SHOP, WAL = Path("work/shop.duckdb"), Path("work/shop.duckdb.wal")
COPY, COPY_WAL = Path("work/copy.duckdb"), Path("work/copy.duckdb.wal")


def make_shop() -> tuple[bytes, list[int]]:
    """Make a small database with five commits. Return its diary, and where each commit ends in it."""
    SHOP.parent.mkdir(exist_ok=True)
    for old in (SHOP, WAL):
        old.unlink(missing_ok=True)
    with duckdb.connect(str(SHOP)) as database:
        database.execute("CREATE TABLE saved (commit_no INTEGER, client_no VARCHAR, balance DECIMAL(15, 2))")
        database.execute("CHECKPOINT")
        ends = [0]
        for number in range(1, 6):
            # Two rows belong together: they come in one transaction.
            database.execute("INSERT INTO saved VALUES (?, '0004127', 150000), (?, '0000815', 19500.50)", [number, number])
            ends.append(WAL.stat().st_size)
        database.execute("PRAGMA disable_checkpoint_on_shutdown")
    return WAL.read_bytes(), ends


def rows_after(diary: bytes | None) -> list[int]:
    """Open a copy of the database with this diary, and return the numbers of the commits that are there."""
    shutil.copy(SHOP, COPY)
    COPY_WAL.unlink(missing_ok=True)
    if diary is not None:
        COPY_WAL.write_bytes(diary)
    with duckdb.connect(str(COPY)) as database:
        return [number for (number,) in database.execute("SELECT DISTINCT commit_no FROM saved ORDER BY ALL").fetchall()]


if __name__ == "__main__":
    diary, ends = make_shop()
    print(f"after 5 commits: {SHOP.stat().st_size:,} bytes in the database, about {round(len(diary), -3):,} in the diary")
    print("each commit made the diary longer:", ends == sorted(set(ends)))
    for words, cut in (("the whole diary", ends[5]), ("one byte is missing", ends[5] - 1),
                       ("up to the middle of commit 3", (ends[2] + ends[3]) // 2), ("the first 10 bytes", 10)):
        print(f"{words:<30} commits {rows_after(diary[:cut])}")
    print(f"{'somebody deletes the diary':<30} commits {rows_after(None)}")
