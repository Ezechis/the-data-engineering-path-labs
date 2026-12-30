"""Does the watch ring when it should, and is it silent when it should be? A tiny firm, made for each test."""

import csv
from datetime import datetime
from pathlib import Path

import alive
import duckdb
import pytest
import watch

MONDAY = datetime(2027, 1, 4, 8)
CHECKS = {check.name: check for check in watch.read_checks()}


@pytest.fixture
def firm():
    """Return a database with two working weeks: Lagos has a trade every half hour, and Kano every second hour."""
    database = duckdb.connect()
    database.execute("CREATE TABLE letters (written_at TIMESTAMP, sent_at TIMESTAMP)")
    database.execute("CREATE TABLE runs (evening DATE, step VARCHAR, began_at TIMESTAMP, ended_at TIMESTAMP, lines INT, result VARCHAR)")
    database.execute("CREATE TABLE disk (seen_at TIMESTAMP, per_cent DOUBLE)")
    database.execute("""
        CREATE TABLE half_hours AS
        SELECT begins_at, row_number() OVER (ORDER BY begins_at) AS number
        FROM (SELECT $monday + to_days(CAST(day AS INT)) + to_minutes(30 * half) AS begins_at
              FROM range(12) AS days(day), range(16) AS halves(half) WHERE day % 7 < 5)""", {"monday": MONDAY})
    database.execute("""
        CREATE TABLE lines AS
        SELECT begins_at + INTERVAL 3 MINUTE AS arrived_at, 'LAG' AS branch FROM half_hours
        UNION ALL
        SELECT begins_at + INTERVAL 5 MINUTE, 'KAN' FROM half_hours WHERE number % 4 = 1""")
    yield database
    database.close()


def found(database, check: str, now: str) -> list[str]:
    """Return what one question finds at that moment."""
    return [name for name, _ in watch.ask(database, CHECKS[check], datetime.fromisoformat(now))]


def test_a_branch_that_is_quiet_for_too_long_rings(firm):
    firm.execute("DELETE FROM lines WHERE branch = 'KAN' AND arrived_at > '2027-01-13 12:00'")
    assert found(firm, "1_quiet", "2027-01-13 13:00") == []
    assert found(firm, "1_quiet", "2027-01-14 09:00") == ["KAN"]


def test_nights_and_weekends_do_not_count(firm):
    assert found(firm, "1_quiet", "2027-01-11 07:30") == []


def test_a_queue_of_letters_rings(firm):
    firm.execute("INSERT INTO letters SELECT TIMESTAMP '2027-01-05 18:40', NULL FROM range(31)")
    assert found(firm, "2_behind", "2027-01-05 18:45") == []
    assert found(firm, "2_behind", "2027-01-06 08:00") == ["letters"]


def test_trades_under_the_wrong_branch_ring_although_the_total_is_as_always(firm):
    firm.execute("UPDATE lines SET branch = 'KAN' WHERE branch = 'LAG' AND arrived_at BETWEEN '2027-01-14 10:00' AND '2027-01-14 15:00'")
    firm.execute("INSERT INTO lines SELECT TIMESTAMP '2027-01-14 15:10', 'LAG' FROM range(10)")
    assert "KAN" not in found(firm, "3_uneven", "2027-01-13 16:00")
    assert found(firm, "3_uneven", "2027-01-14 16:00") == ["KAN"]


@pytest.mark.parametrize(("ended", "expected"), [("2027-01-06 18:50", []), ("2027-01-06 21:10", ["the page"]), (None, ["the page"])])
def test_the_page_is_late(firm, ended, expected):
    if ended:
        firm.execute("INSERT INTO runs VALUES ('2027-01-06', 'page', '2027-01-06 18:45', $ended, 0, 'good')", {"ended": ended})
    assert found(firm, "4_late", "2027-01-06 19:00") == []
    assert found(firm, "4_late", "2027-01-06 19:30") == expected


def test_no_page_is_expected_on_a_saturday(firm):
    assert found(firm, "4_late", "2027-01-09 20:00") == []


def test_a_question_that_cannot_be_asked_is_a_trouble(firm):
    firm.execute("DROP TABLE disk")
    assert found(firm, "5_disk", "2027-01-06 12:00") == ["the watch"]


def test_a_trouble_is_said_once_and_again_only_after_a_quiet_day(firm, monkeypatch, tmp_path, capsys):
    monkeypatch.setattr(watch, "LAST_LOOK", tmp_path / "last_look.txt")
    monkeypatch.setattr(watch, "FIRST", datetime(2027, 1, 4, 8))
    disk = CHECKS["5_disk"]._replace(tell="now")
    full = {4: 85, 5: 79, 8: 85}                     # full on Monday, not quite on Tuesday, and full again on Friday
    for day, per_cent in full.items():
        firm.execute("INSERT INTO disk VALUES ($at, $per_cent)", {"at": datetime(2027, 1, day, 6), "per_cent": per_cent})
    troubles, _, _ = watch.play(firm, [disk], datetime(2027, 1, 8, 12))
    assert [trouble.since for trouble in troubles] == [datetime(2027, 1, 4, 8), datetime(2027, 1, 8, 8)]
    assert capsys.readouterr().out.count("What to do") == 2


def test_the_page_in_the_morning_comes_also_when_nothing_is_on_it(monkeypatch, tmp_path):
    monkeypatch.setattr(watch, "SAID", tmp_path / "said.csv")
    with open(watch.SAID, "w", encoding="utf-8", newline="") as file:
        csv.writer(file).writerow(watch.HEADINGS)
    assert watch.morning(datetime(2027, 1, 6, 8), list(CHECKS.values())).endswith("No troubles open.")


def test_every_question_has_a_page_and_every_page_a_question():
    assert {check.page for check in CHECKS.values()} == {place.as_posix() for place in Path("pages").glob("*.md")}
    assert {check.tell for check in CHECKS.values()} <= {"now", "in the morning"}


def test_somebody_notices_when_the_watch_itself_stops(monkeypatch, tmp_path):
    monkeypatch.setattr(alive, "LAST_LOOK", tmp_path / "last_look.txt")
    assert alive.main(["2027-01-06 09:00"]) == 1
    alive.LAST_LOOK.write_text("2027-01-05 22:00:00\n", encoding="utf-8")
    assert alive.main(["2027-01-06 08:30"]) == 0
    assert alive.main(["2027-01-06 09:30"]) == 1
