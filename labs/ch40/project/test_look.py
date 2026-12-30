"""Does each question about an evening find what it is there for? The database and the lists are made up in the test."""

import sys
from datetime import date
from pathlib import Path

import duckdb
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import land  # noqa: E402
import look  # noqa: E402
import market  # noqa: E402

CHECKS = Path(__file__).resolve().parents[1] / "checks/evening"
DAYS = [date(2027, 1, day) for day in (18, 19, 20, 21)]
TODAY = DAYS[-1]


@pytest.fixture(autouse=True)
def an_evening(tmp_path, monkeypatch):
    """Four lists of two shares, one trade of ours on the last day, and two clients."""
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(look, "CHECKS", CHECKS)
    Path("work").mkdir()
    with duckdb.connect(look.DATABASE) as database:
        database.execute("CREATE TABLE dim_security AS SELECT 1 AS security_key, 'CHIBANK' AS symbol")
        database.execute("CREATE TABLE fact_trades AS SELECT DATE '2027-01-21' AS day, 1 AS security_key, 100 AS quantity, 7600.00 AS naira")
        database.execute("""CREATE TABLE dim_client AS SELECT * FROM (VALUES
            ('0013350', 'Kola Bello', 'Ibadan', true, DATE '2026-01-01'), ('0052216', 'Kola Bello', 'Abuja', true, DATE '2026-01-01'))
            AS v (client_no, client, city, is_newest, valid_from)""")
    for day in DAYS:
        keep(day, "CHIBANK,1000,50000,3800000.00", "BETAOIL,1000,20000,1800000.00")


def keep(day: date, *totals: str) -> None:
    """Keep the exchange's totals of one day."""
    lines = [",".join(market.HEADINGS), *(f"{day},{line}" for line in totals)]
    land.keep(("\n".join(lines) + "\n").encode(), "market_days", day, "totals.csv")


def change(sql: str) -> None:
    """Change something in the database."""
    with duckdb.connect(look.DATABASE) as database:
        database.execute(sql)


def test_a_good_evening_is_let_through(capsys):
    assert look.main(str(TODAY)) == 0
    assert capsys.readouterr().out == "7 questions about 1 evening, to be held back: none\n"


@pytest.mark.parametrize(("totals", "words"), [
    (["CHIBANK,400,50000,3800000.00", "BETAOIL,400,20000,1800000.00"], "800 deals, and the middle of the last 3 lists is 2000"),
    (["CHIBANK,1000,50000,4300000.00", "BETAOIL,1000,20000,1800000.00"], "CHIBANK: 86.00 on the exchange, and 76.00 for our clients"),
    (["CHIBANK,1000,40,3040.00", "BETAOIL,1000,20000,1800000.00"], "CHIBANK: 100 shares are ours, and the exchange has 40"),
])
def test_what_cannot_be_true_is_held_back(capsys, totals, words):
    keep(TODAY, *totals)
    assert look.main(str(TODAY)) == 1
    assert words in capsys.readouterr().out


def test_an_evening_without_a_list_is_held_back(capsys):
    assert look.main("2027-01-22") == 1
    assert "there are no totals of the exchange" in capsys.readouterr().out


def test_what_may_be_right_is_only_said(capsys):
    keep(TODAY, "CHIBANK,2000,50000,3800000.00")
    change("INSERT INTO dim_client VALUES ('0070012', 'Kola Bello', 'Abuja', true, DATE '2026-01-01')")
    assert look.main(str(TODAY)) == 0
    said = capsys.readouterr().out
    assert "BETAOIL was in the last list" in said and "Kola Bello, Abuja: 0052216 and 0070012" in said


def test_a_line_that_was_put_aside_is_not_forgotten(capsys):
    land.keep(b'day,line_no,line\n2027-01-12,7,"7,deal,CHIBANK,4O0"\n', "market_aside", date(2027, 1, 12), "lines.csv")
    assert look.main(str(TODAY)) == 0
    assert "line 7 of 2027-01-12 has been aside for 9 days" in capsys.readouterr().out
    Path("docs").mkdir()
    look.ANSWERED.write_text("day,line_no,asked_by,answer\n2027-01-12,7,Ada,400\n", encoding="utf-8")
    look.main(str(TODAY))
    assert "aside for" not in capsys.readouterr().out


def test_a_question_has_to_say_what_follows(tmp_path):
    (tmp_path / "one.sql").write_text("SELECT 1 AS what", encoding="utf-8")
    with pytest.raises(ValueError, match="hold back or say so"):
        look.read_check(tmp_path / "one.sql")
