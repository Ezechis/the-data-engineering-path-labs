"""A small lake: two evenings in January, and something that was put right in February."""

import os
import shutil
from datetime import date
from pathlib import Path
from threading import Thread

import depot
import duckdb
import lake as lakes
import pytest
import second_copy
from visitor import Visitor

FIRST = [("T-1", "2027-01-28", "Lagos", 1000), ("T-2", "2027-01-28", "Kano", 500)]
SECOND = [*FIRST, ("T-3", "2027-01-29", "Lagos", 300)]
RIGHT = [("T-1", "2027-01-28", "Lagos", 100), *SECOND[1:], ("T-4", "2027-02-01", "Kano", 50)]


def office(*rows) -> Path:
    """Say what the trades look like now. The database is made anew each time, as every night."""
    Path("work.duckdb").unlink(missing_ok=True)
    with duckdb.connect("work.duckdb") as database:
        database.execute("CREATE TABLE wide_trades (trade_id VARCHAR, day DATE, branch VARCHAR, client_no VARCHAR, client VARCHAR,"
                         " symbol VARCHAR, side VARCHAR, quantity INTEGER, naira DECIMAL(18,2), commission_ngn DECIMAL(18,2))")
        database.executemany("INSERT INTO wide_trades VALUES (?, ?, ?, 'C-1', 'Halima Yusuf', 'ALPHA', 'buy', 100, ?, 1)", rows)
    return Path("work.duckdb")


@pytest.fixture(scope="module")
def made(tmp_path_factory):
    """January is closed on its last evening. On 1 February somebody takes a nought away. This is done once for all tests."""
    folder, home = tmp_path_factory.mktemp("lake"), Path.cwd()
    os.chdir(folder)
    for evening, rows in ((date(2027, 1, 28), FIRST), (date(2027, 1, 29), SECOND), (date(2027, 2, 1), RIGHT)):
        with lakes.open_lake() as lake:
            lakes.keep(lake, evening, office(*rows))
            if evening == date(2027, 1, 29):
                lakes.close(lake, "2027-01")
    os.chdir(home)
    return folder


@pytest.fixture
def lake(made, tmp_path, monkeypatch):
    """Each test gets a copy of its own."""
    shutil.copytree(made, tmp_path / "project")
    monkeypatch.chdir(tmp_path / "project")
    with lakes.open_lake() as lake:
        yield lake


def test_a_closed_month_stays_as_it_was(lake):
    page = lakes.month_page(lake, "2027-01")
    assert "1,800.00" in page and "900.00" in page
    assert "put right since: 1" in page
    assert "T-1  struck out" in page and "T-1  today" in page and "T-4" not in page


def test_an_evening_without_news_is_no_version(lake):
    before = lakes.versions(lake)
    assert "nothing is different" in lakes.keep(lake, date(2027, 2, 2), office(*RIGHT))
    assert lakes.versions(lake) == before


def test_a_month_is_closed_once_and_only_when_it_is_over(lake):
    with pytest.raises(ValueError, match="closed already"):
        lakes.close(lake, "2027-01")
    with pytest.raises(ValueError, match="not over"):
        lakes.close(lake, "2027-02")
    with pytest.raises(ValueError, match="never closed"):
        lakes.month_page(lake, "2026-12")


def test_cleaning_lets_versions_go_and_changes_no_number(lake):
    before, page = lakes.versions(lake), lakes.month_page(lake, "2027-01")
    assert "every number as before" in lakes.clean(lake, last=1)
    assert len(lakes.versions(lake)) < len(before)
    assert lakes.month_page(lake, "2027-01") == page


def test_no_name_of_a_client_gets_in(lake):
    names = [row[0] for row in lake.execute("DESCRIBE trades").fetchall()]
    assert "client_no" in names and "client" not in names


def test_the_last_weekday():
    assert lakes.last_weekday(date(2027, 1, 1)) == date(2027, 1, 29)
    assert lakes.last_weekday(date(2027, 3, 1)) == date(2027, 3, 31)


def test_the_second_copy_has_the_register_and_its_papers(made, tmp_path, monkeypatch):
    shutil.copytree(made, tmp_path / "project")
    monkeypatch.chdir(tmp_path / "project")
    ours = depot.open_depot(tmp_path / "stick", port=0)
    Thread(target=ours.serve_forever, daemon=True).start()
    copy = Visitor(second_copy.BUCKET, f"http://127.0.0.1:{ours.server_port}")
    assert second_copy.send_lake(copy) > 1
    assert second_copy.send_lake(copy) == 0
    with lakes.open_lake() as lake:
        page = lakes.month_page(lake, "2027-01")
    shutil.rmtree("lake")
    assert second_copy.back_lake(copy) > 1
    with lakes.open_lake() as lake:
        assert lakes.month_page(lake, "2027-01") == page
    ours.shutdown()
    ours.server_close()
