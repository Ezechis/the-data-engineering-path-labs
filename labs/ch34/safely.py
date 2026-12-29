"""Put something new in the place of something old, as a whole or not at all.

    python src/safely.py work/new.duckdb work/markets.duckdb      a new database takes the old one's name
"""

import os
import sys
from pathlib import Path

import duckdb


def write(target: Path, body: bytes) -> None:
    """Write beside the target first, and give the new file its name when it is complete and on the disk."""
    part = target.with_name(target.name + ".part")
    with open(part, "wb") as file:
        file.write(body)
        file.flush()
        os.fsync(file.fileno())
    if target.exists():
        target.chmod(0o644)     # Windows does not let anybody replace a file that is locked
    os.replace(part, target)


def diary(database: Path) -> Path:
    """Return the file in which DuckDB keeps what is not yet in the database itself."""
    return database.with_name(database.name + ".wal")


def change_places(new: Path, old: Path) -> None:
    """Give a new database the old one's name. If anything is wrong, the old one stays, with its diary."""
    if diary(new).exists():
        raise RuntimeError(f"{new} was not closed properly")
    duckdb.connect(str(new), read_only=True).close()       # does it open at all?
    if old.exists():
        with duckdb.connect(str(old)) as database:         # reads in the diary, and fails if somebody else is writing
            database.execute("CHECKPOINT")
        if diary(old).exists():
            raise RuntimeError(f"{diary(old)} is still there, so {old} is in use")
    os.replace(new, old)


if __name__ == "__main__":
    try:
        change_places(Path(sys.argv[1]), Path(sys.argv[2]))
    except (RuntimeError, OSError, duckdb.Error) as error:
        sys.exit(f"ERROR: {sys.argv[2]} was not replaced: {error}")
