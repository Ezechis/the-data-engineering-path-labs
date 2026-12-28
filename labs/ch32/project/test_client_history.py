"""The history of the clients is made from every list, and from nothing that was refused."""

import sys
from datetime import date
from pathlib import Path

import duckdb
import pytest

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT / "src"))
import client_history  # noqa: E402
import land  # noqa: E402

HEADING = "client_no,name,city,risk_profile\n"


@pytest.fixture
def lists(tmp_path, monkeypatch):
    """Return an empty project with a database that has one slip, and a function that keeps a list."""
    monkeypatch.chdir(tmp_path)
    Path("agreements").mkdir()
    Path(client_history.AGREEMENT).write_bytes((PROJECT / client_history.AGREEMENT).read_bytes())
    with duckdb.connect("small.duckdb") as database:
        database.execute((PROJECT / "sql" / "slips.sql").read_text(encoding="utf-8"))
        database.execute("INSERT INTO slips VALUES ('S-1', '0004127', 'city', 'Abuja', '2026-03-14', '2026-03-17')")

    def keep(day: str, *rows: str) -> None:
        land.keep((HEADING + "\n".join(rows) + "\n").encode(), "clients", date.fromisoformat(day), "clients.csv")
    return keep


def lines() -> list[tuple]:
    """Return the history: city, from and until."""
    with duckdb.connect("small.duckdb") as database:
        return database.execute("SELECT city, valid_from::VARCHAR, valid_until::VARCHAR FROM client_history ORDER BY 2").fetchall()


def test_a_move_begins_on_the_day_of_the_slip_and_not_on_the_day_of_the_list(lists):
    lists("2026-02-02", "0004127,Adaeze Obi,Lagos,2")
    lists("2026-04-01", "0004127,Adaeze Obi,Abuja,2")
    assert client_history.main("small.duckdb") == 0
    assert lines() == [("Lagos", "2026-01-01", "2026-03-14"), ("Abuja", "2026-03-14", "9999-12-31")]


def test_the_newer_copy_of_a_list_counts(lists):
    lists("2026-02-02", "0004127,Adaeze Obi,Enugu,2")
    lists("2026-02-02", "0004127,Adaeze Obi,Lagos,2")
    assert client_history.main("small.duckdb") == 0
    assert [city for city, *_ in lines()] == ["Lagos"]


def test_if_one_list_is_refused_the_old_history_stays(lists):
    lists("2026-02-02", "0004127,Adaeze Obi,Lagos,2")
    assert client_history.main("small.duckdb") == 0
    before = lines()
    lists("2026-04-01", "4127,Adaeze Obi,Abuja,2")
    assert client_history.main("small.duckdb") == 1
    assert lines() == before
