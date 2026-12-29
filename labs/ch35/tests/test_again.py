"""Run it again: twice, in the wrong order, killed in the middle, and a week at once."""

import subprocess
import sys
from datetime import date, datetime
from itertools import permutations
from pathlib import Path

import day as job
import duckdb
import office
import pay
import put_in
import pytest

LAB = Path(__file__).resolve().parents[1]
FRIDAY = datetime(2027, 1, 15, 9)
DAYS = ["2027-01-12", "2027-01-13", "2027-01-14"]
STATEMENTS = ("page.sql", "upsert.sql", "careful.sql")


@pytest.fixture(autouse=True)
def own_folder(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    for name in STATEMENTS:
        Path(name).write_bytes((LAB / name).read_bytes())


def ask(file: str, question: str) -> list[tuple]:
    with duckdb.connect(file) as database:
        return database.execute(question).fetchall()


def page() -> list[tuple]:
    return ask("page.duckdb", "FROM sales ORDER BY ALL")


def test_the_job_that_adds_counts_a_day_three_times():
    office.until(FRIDAY)
    for _ in range(3):
        subprocess.run([sys.executable, LAB / "tunde.py"], check=True, capture_output=True)
    assert ask("page.duckdb", "SELECT day, sum(trades) FROM sales GROUP BY day") == [(date(2027, 1, 14), 27)]


def test_a_day_made_three_times_is_there_once():
    office.until(FRIDAY)
    job.main(["2027-01-14"])
    once = page()
    job.main(["2027-01-14", "2027-01-14"])
    assert page() == once and sum(row[3] for row in once) == 9
    assert ask("page.duckdb", "SELECT count(*), count(DISTINCT fingerprint) FROM runs") == [(3, 1)]


def test_the_order_of_the_days_does_not_matter():
    office.until(FRIDAY)
    pages = []
    for order in permutations(DAYS):
        Path("page.duckdb").unlink(missing_ok=True)
        job.main(list(order))
        pages.append(page())
    assert all(other == pages[0] for other in pages)


def test_when_the_light_goes_out_in_the_middle_the_old_day_is_still_there():
    office.until(FRIDAY)
    job.main(["2027-01-14"])
    before = page()
    killed = subprocess.run([sys.executable, LAB / "day.py", "2027-01-14", "--dark"], capture_output=True, text=True)
    assert killed.returncode == 1 and "the light goes out" in killed.stdout
    assert page() == before
    assert ask("page.duckdb", "SELECT count(*) FROM runs") == [(1,)], "a run that did not end is not in the book"


def test_a_trade_that_was_taken_out_leaves_the_page():
    office.until(datetime(2027, 1, 12, 18))
    job.main(["2027-01-12"])
    line = (date(2027, 1, 12), "ONI", "ALPHACEM")
    assert line in [row[:3] for row in page()]
    office.until(FRIDAY)
    job.main(["2027-01-12"])
    assert line not in [row[:3] for row in page()]


def test_only_days_that_nobody_looked_at_are_missing(capsys):
    office.until(FRIDAY)
    job.main(DAYS)
    capsys.readouterr()
    job.main(["missing", "2027-01-14"])
    made = [line[:10] for line in capsys.readouterr().out.splitlines()]
    assert made == [f"2027-01-{number:02}" for number in range(4, 12)], "Saturday and Sunday too"
    job.main(["missing", "2027-01-14"])
    assert capsys.readouterr().out == "no day is missing\n"


@pytest.mark.parametrize(("statement", "quantity"), [("upsert.sql", 6000), ("careful.sql", 6500)])
def test_old_news_does_not_cover_new(statement, quantity):
    with duckdb.connect() as trades:
        for answer in ("2027-01-12", "2027-01-13", "2027-01-12"):
            put_in.put_in(trades, statement, (LAB / "answers" / f"{answer}.csv").as_posix())
        found = trades.execute("SELECT quantity FROM trades WHERE trade_id = 'T-1355'").fetchall()
    assert found == [(quantity,)]


def test_every_version_is_kept_and_only_one_counts(monkeypatch):
    monkeypatch.chdir(LAB)
    steps = (LAB / "versions.sql").read_text(encoding="utf-8").split("-- Step ")
    append, view = steps[2].partition("\n")[2].split(";")[0], steps[4].partition("\n")[2].split(";")[0]
    with duckdb.connect() as rates:
        rates.execute(steps[1].partition("\n")[2])
        for _ in range(3):
            rates.execute(append)
        rates.execute(view)
        assert rates.execute("SELECT count(*) FROM rates_told").fetchall() == [(6,)]
        assert rates.execute("SELECT count(*), count(DISTINCT rate_date) FROM rates").fetchall() == [(4, 4)]


@pytest.mark.parametrize(("number", "paid"), [(None, 147000), ("P-88", 49000)])
def test_a_payment_with_a_number_is_made_once(number, paid):
    with duckdb.connect() as book:
        pay.ask(pay.Bank(book), "0004127", 49000, number)
        assert book.execute("SELECT sum(naira) FROM payments").fetchall() == [(paid,)]
