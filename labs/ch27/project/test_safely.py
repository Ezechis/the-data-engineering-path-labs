"""The light may go at any step. Nothing that was kept is lost, and nothing half is taken for a whole."""

import os
import shutil
import subprocess
import sys
from datetime import date
from pathlib import Path

import duckdb
import land
import pytest
import safely

PROJECT = Path(__file__).resolve().parents[1]

DAY = date(2026, 3, 31)


class LightOut(Exception):
    """The light has gone."""


@pytest.fixture
def raw(tmp_path, monkeypatch):
    """An empty raw/ in which one file has already been kept."""
    monkeypatch.chdir(tmp_path)
    land.keep(b"the list of yesterday", "rates", date(2026, 3, 30), "list.json")


def the_light_goes(monkeypatch, step: int) -> None:
    """Let the light go before this step. Each file has two of them: to the disk, and the new name."""
    steps = iter(range(1, 100))

    def until_then(real):
        def do(*words):
            if next(steps) == step:
                raise LightOut
            return real(*words)
        return do

    monkeypatch.setattr(os, "fsync", until_then(os.fsync))
    monkeypatch.setattr(os, "replace", until_then(os.replace))


@pytest.mark.parametrize("step", [1, 2, 3, 4])
def test_the_light_goes_while_a_file_is_kept(raw, monkeypatch, step):
    with monkeypatch.context() as accident:
        the_light_goes(accident, step)
        with pytest.raises(LightOut):
            land.keep(b"the list of today", "rates", DAY, "list.json")
    assert land.newest("rates") == {"2026-03-30": "raw/rates/2026-03-30/1/list.json"}
    assert not [fault for fault in land.faults() if fault.startswith(("CHANGED", "GONE"))]

    place, is_new = land.keep(b"the list of today", "rates", DAY, "list.json")      # once more
    assert (is_new, Path(place).read_bytes()) == (True, b"the list of today")
    assert land.faults() == [] and len(land.register()) == 2


def test_there_are_no_more_than_four_steps(raw, monkeypatch):
    the_light_goes(monkeypatch, 5)
    land.keep(b"the list of today", "rates", DAY, "list.json")
    assert land.faults() == []


def make(database: Path, price: int) -> None:
    """Make a small database with one price in it."""
    with duckdb.connect(str(database)) as connection:
        connection.execute(f"CREATE TABLE prices AS SELECT {price} AS close")


def prices(database: Path) -> list[int]:
    with duckdb.connect(str(database)) as connection:
        return [price for (price,) in connection.execute("SELECT close FROM prices ORDER BY close").fetchall()]


@pytest.fixture
def places(tmp_path):
    """Yesterday's database, and today's. Somebody saved one more price in yesterday's, and then the light went."""
    old, new = tmp_path / "markets.duckdb", tmp_path / "new.duckdb"
    make(old, 97)
    make(new, 98)
    last_words = f"import duckdb, os; d = duckdb.connect({str(old)!r}); d.execute('INSERT INTO prices VALUES (99)'); os._exit(1)"
    subprocess.run([sys.executable, "-c", last_words], check=False)
    assert safely.diary(old).exists()
    return old, new


def test_a_new_database_that_is_no_good_changes_nothing(places):
    old, new = places
    new.write_bytes(b"this is not a database")
    with pytest.raises(duckdb.Error):
        safely.change_places(new, old)
    assert prices(old) == [97, 99]      # with what was only in the diary


def test_a_good_one_takes_its_place_and_no_diary_is_left(places):
    old, new = places
    safely.change_places(new, old)
    assert prices(old) == [98] and not new.exists() and not safely.diary(old).exists()


def test_a_missing_file_stops_the_build_before_anything_is_touched(tmp_path):
    shutil.copytree(PROJECT / "sql", tmp_path / "sql")
    shutil.copy(PROJECT / "make_db.sh", tmp_path)
    (tmp_path / "sql" / "prices.sql").unlink()
    (tmp_path / "work").mkdir()
    make(tmp_path / "work" / "markets.duckdb", 97)
    # shutil.which, because Windows would look for a bash of its own first.
    built = subprocess.run([shutil.which("bash"), "make_db.sh"], cwd=tmp_path, capture_output=True, text=True)
    assert built.returncode == 1 and "MISSING: sql/prices.sql" in built.stderr
    assert prices(tmp_path / "work" / "markets.duckdb") == [97]
    assert [path.name for path in (tmp_path / "work").iterdir()] == ["markets.duckdb"]
