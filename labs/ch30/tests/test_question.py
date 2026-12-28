"""Is one row one trade, is none of them lost, and does the program that counts notice when it is not so?"""

import re
from pathlib import Path

import duckdb
import pytest
from one_row import count, repeats
from yours import fault

LAB = Path(__file__).parent.parent


def steps(file: str) -> list[str]:
    """Return the statements of a file, one for each numbered step."""
    return re.split(r"^-- Step \d+:.*\n", (LAB / file).read_text(encoding="utf-8"), flags=re.MULTILINE)[1:]


@pytest.fixture
def year(monkeypatch):
    """Return a database in memory, with the tables of the lab in it."""
    monkeypatch.chdir(LAB)
    with duckdb.connect() as database:
        for file in ("tables.sql", "load.sql"):
            database.execute((LAB / file).read_text(encoding="utf-8"))
        yield database


@pytest.fixture
def report(year):
    """Return the same database, with the report as it was built in the end."""
    year.execute((LAB / "trade_report.sql").read_text(encoding="utf-8"))
    return year


def test_one_row_is_one_trade(report):
    assert count(report, "trade_report", "trade_id") == (300, 300, 0)


def test_no_trade_is_lost_and_none_is_new(report):
    apart = "SELECT trade_id FROM {} EXCEPT SELECT trade_id FROM {}"
    assert report.execute(apart.format("trades", "trade_report")).fetchall() == []
    assert report.execute(apart.format("trade_report", "trades")).fetchall() == []


def test_the_naira_agree_with_the_simplest_question(report):
    ours, simplest = report.execute("""
        SELECT (SELECT sum(naira) FROM trade_report), (SELECT sum(quantity * price_ngn) FROM trades)""").fetchone()
    assert ours == simplest


def test_the_commission_is_that_of_the_last_note(report):
    ours, last = report.execute("""
        SELECT (SELECT sum(commission_ngn) FROM trade_report),
               (SELECT sum(commission) FROM (
                    SELECT max_by(commission_ngn, note_no) AS commission FROM contract_notes GROUP BY trade_id))""").fetchone()
    assert ours == last


def test_the_first_try_is_caught(year):
    year.execute((LAB / "first_try.sql").read_text(encoding="utf-8"))
    assert count(year, "trade_report", "trade_id") == (303, 300, 0)
    assert [name for name, _ in repeats(year, "trade_report", "trade_id")] == ["T-1062", "T-1103", "T-1216"]


def test_a_blank_in_the_key_is_counted(year):
    year.execute("CREATE TABLE half AS SELECT * FROM (VALUES ('Kano', 1), ('Kano', NULL), (NULL, 1)) AS v (branch, month)")
    assert count(year, "half", "branch, month")[2] == 2


def test_two_columns_can_name_a_row_together(year):
    year.execute(steps("grain.sql")[0])
    rows, different, _ = count(year, "branch_months", "branch, month")
    assert rows == different
    assert repeats(year, "branch_months", "branch")


def test_the_two_samples(report):
    first_try, good = ((LAB / "sample" / name).read_text(encoding="utf-8") for name in ("first_try.md", "best_clients.md"))
    assert "Kola Bello is there 2 times" in fault(first_try, report)
    assert fault(good, report) == ""


@pytest.mark.parametrize(("old", "new", "hint"), [
    ("- **Asked by:** Emeka. He wants to write to them before the New Year.\n", "", '"Asked by" is not there'),
    ("trades whose note has not been sent yet.", "", '"Left out, and said so"'),
    ("```sql", "```", "no query"),
    ("**Key:** client_no", "**Key:** number", "The key names number"),
    ("FROM trade_report", "FROM trade_reports", "DuckDB cannot answer"),
    ("GROUP BY", "WHERE client = 'Nobody'\nGROUP BY", "finds no rows"),
])
def test_a_sheet_with_something_missing(report, old, new, hint):
    good = (LAB / "sample" / "best_clients.md").read_text(encoding="utf-8")
    assert old in good
    assert hint in fault(good.replace(old, new), report)
