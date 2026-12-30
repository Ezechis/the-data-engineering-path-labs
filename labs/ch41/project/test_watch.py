"""Does the watch ring when it should, and is it quiet when it should be? The database is made up in the test."""

import csv
import sys
from datetime import date, timedelta
from pathlib import Path

import duckdb
import pytest

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT / "src"))
import watch  # noqa: E402

FIRST = date(2027, 1, 4)
DAYS = [FIRST + timedelta(days=many) for many in range(56)]
WORKING = [day for day in DAYS if day.weekday() < 5]
MONDAY = date(2027, 2, 15)


@pytest.fixture(autouse=True)
def a_project(tmp_path, monkeypatch):
    """Eight weeks. Lagos deals every day, and Onitsha every third working day. Everything is as it should be."""
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(watch, "CHECKS", PROJECT / "checks/watch")
    Path("work").mkdir()
    Path("docs").mkdir()
    made(MONDAY)
    change("CREATE TABLE dim_branch AS FROM (VALUES (1, 'Lagos'), (2, 'Onitsha')) AS v (branch_key, branch)", """
        CREATE TABLE dim_day AS
        SELECT day, count(*) FILTER (isodow(day) <= 5) OVER (ORDER BY day) AS trading_day_no
        FROM (SELECT CAST(unnest(generate_series(DATE '2027-01-04', DATE '2027-02-28', INTERVAL 1 DAY)) AS DATE) AS day)""", """
        CREATE TABLE fact_trades AS
        SELECT day, branch_key FROM dim_day, dim_branch
        WHERE isodow(day) <= 5 AND (branch_key = 1 OR trading_day_no % 3 = 1)""", """
        CREATE TABLE published AS SELECT 'US DOLLAR' AS currency, day AS rate_date FROM dim_day WHERE isodow(day) <= 5""")


def made(evening: date) -> None:
    """Write the book of the evenings, with this one as the last."""
    Path("docs/runs.csv").write_text(f"evening,trades\n2027-01-04,9\n{evening},400\n", encoding="utf-8", newline="\n")


def change(*statements: str) -> None:
    """Change something in the database."""
    with duckdb.connect(watch.DATABASE) as database:
        for statement in statements:
            database.execute(statement)


def said(capsys, evening: date, *more: str) -> str:
    """Look at one evening, and return what was said."""
    assert watch.main([str(evening), *more]) == 0
    return capsys.readouterr().out


def test_all_is_well_and_it_says_so(capsys):
    assert said(capsys, MONDAY) == "Monday, 15 February: 3 of 3 questions asked, no troubles open\n"


def test_a_branch_that_is_silent_for_too_long(capsys):
    change("DELETE FROM fact_trades WHERE branch_key = 1 AND day > '2027-02-10'")
    assert "no troubles" in said(capsys, date(2027, 2, 11), "--try")           # one day without a trade is nothing yet
    words = said(capsys, date(2027, 2, 12), "--try")
    assert "nothing since Wednesday, 10 February. That is 2 working days" in words and "never more than 1" in words


def test_a_small_branch_may_be_silent_for_longer(capsys):
    change("DELETE FROM fact_trades WHERE branch_key = 2 AND day > '2027-02-08'")
    last = max(day for day in WORKING[::3] if day <= date(2027, 2, 8))
    quiet_for = {day: "Onitsha" in said(capsys, day, "--try") for day in WORKING if last < day <= MONDAY}
    assert [day for day, rang in quiet_for.items() if rang] == [day for day in quiet_for if WORKING.index(day) - WORKING.index(last) > 4]


def test_a_weekend_is_no_silence():
    quiet = watch.read_check(watch.CHECKS / "2_a_quiet_branch.sql")
    with duckdb.connect(watch.DATABASE, read_only=True) as database:
        assert not [day for day in DAYS[14:] if watch.ask(database, quiet, day)]


def test_a_branch_that_stopped_long_ago_still_rings(capsys):
    change("DELETE FROM fact_trades WHERE branch_key = 1 AND day > '2027-01-13'")
    assert "Tell somebody now: Lagos" in said(capsys, MONDAY, "--try")


def test_old_rates_can_wait_until_the_morning(capsys):
    change("DELETE FROM published WHERE rate_date > '2027-02-05'")
    assert "Tell in the morning: the dollar" in said(capsys, MONDAY)


def test_if_the_evening_is_missing_nothing_else_is_asked_and_nothing_is_over(capsys):
    change("DELETE FROM published WHERE rate_date > '2027-02-05'")
    said(capsys, MONDAY)
    words = said(capsys, date(2027, 2, 16))
    assert "the last one that was made is Monday, 15 February" in words and "Over" not in words
    assert "1 of 3 questions asked, 2 troubles open" in words


def test_a_trouble_is_told_once_and_then_it_is_over(capsys):
    change("CREATE TABLE kept AS FROM published", "DELETE FROM published WHERE rate_date > '2027-02-05'")
    assert "Tell in the morning" in said(capsys, MONDAY)
    again = said(capsys, MONDAY)
    assert "Tell" not in again and "Still open: the dollar, since 2027-02-15" in again
    change("INSERT INTO published FROM kept")
    made(date(2027, 2, 16))
    assert "Over: the dollar" in said(capsys, date(2027, 2, 16))
    with open(watch.TROUBLES, encoding="utf-8", newline="") as file:
        assert [(line["since"], line["over"]) for line in csv.DictReader(file)] == [("2027-02-15", "2027-02-16")]


def test_a_question_without_an_answer_is_no_good_answer(capsys):
    change("ALTER TABLE published RENAME COLUMN rate_date TO day")
    assert "could not ask this question" in said(capsys, MONDAY)


def test_every_question_has_its_place_on_the_page():
    pages = (PROJECT / "docs/when-it-rings.md").read_text(encoding="utf-8")
    assert all(f"\n## {watch.read_check(place).page}\n" in pages for place in watch.CHECKS.glob("*.sql"))
