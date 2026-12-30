"""A small lake of three evenings, whose numbers one can work out in one's head."""

from pathlib import Path

import clean
import duckdb
import pytest
import tidy
from lake import COLUMNS, fingerprint, lying_there, newest, one_line, open_lake, papers


@pytest.fixture
def con(tmp_path, monkeypatch):
    """Three evenings with two trades each. After the second one, January is closed."""
    monkeypatch.chdir(tmp_path)
    con = open_lake()
    con.execute(f"CREATE TABLE trades ({COLUMNS})")
    con.execute("CREATE TABLE month_ends (month VARCHAR, version INTEGER)")
    con.execute("CREATE TABLE clients (client VARCHAR, name VARCHAR)")
    for number, day in enumerate(("2027-01-28", "2027-01-29", "2027-02-01")):
        with one_line(con, "Ada", f"Evening of {day}"):
            con.execute("INSERT INTO trades SELECT ? * 2 + i, ?, 'Lagos', '1', 'CHI', 100, 1000 FROM range(2) t(i)", [number, day])
        if day == "2027-01-29":
            closed = newest(con)
            con.execute("INSERT INTO month_ends VALUES ('2027-01', ?)", [closed])
    yield con
    con.close()


def closed(con: duckdb.DuckDBPyConnection) -> tuple:
    [(version,)] = con.execute("SELECT version FROM month_ends").fetchall()
    return con.execute(f"SELECT count(*), sum(COLUMNS('^naira')) FROM trades AT (VERSION => {version})").fetchone()


def test_what_is_put_right_later_does_not_change_what_was(con):
    con.execute("UPDATE trades SET naira = 1 WHERE trade = 0")
    con.execute("DELETE FROM trades WHERE trade = 1")
    assert con.execute("SELECT count(*), sum(naira) FROM trades").fetchone() == (5, 4001)
    assert closed(con) == (4, 4000)


def test_without_the_line_a_paper_does_not_count(con):
    before = fingerprint(con), newest(con)
    with pytest.raises(ZeroDivisionError), one_line(con, "Ada", "never"):
        con.execute("INSERT INTO trades SELECT 9, '2027-02-02', 'Kano', '1', 'CHI', 100, 1000")
        print(1 / 0)
    assert (fingerprint(con), newest(con)) == before


def test_a_new_name_writes_no_paper_and_old_papers_answer_to_it(con):
    before = lying_there()
    con.execute("ALTER TABLE trades RENAME naira TO naira_paid")
    assert lying_there() == before
    assert con.execute("SELECT sum(naira_paid) FROM trades").fetchone() == (6000,)
    assert closed(con) == (4, 4000)


def test_tidying_and_cleaning_change_no_number(con, capsys):
    con.execute("DELETE FROM trades WHERE trade = 5")
    Path("files/main/trades/ducklake-lost.parquet").write_bytes(b"from a plug that somebody pulled")
    today = fingerprint(con)
    con.close()
    tidy.main()
    clean.main(really=False)
    assert "ducklake-lost.parquet" in lying_there()
    clean.main(really=True)
    assert "DIFFERENT" not in capsys.readouterr().out
    after = open_lake()
    assert (fingerprint(after), closed(after)) == (today, (4, 4000))
    assert "ducklake-lost.parquet" not in lying_there() and papers(after) <= lying_there().keys()
    after.close()


def test_two_people_and_one_paper(con):
    other = con.cursor()
    other.execute("USE firm")
    con.execute("BEGIN")
    other.execute("BEGIN")
    con.execute("UPDATE trades SET naira = 5 WHERE trade = 0")
    other.execute("UPDATE trades SET naira = 7 WHERE trade = 0")
    other.execute("COMMIT")
    with pytest.raises(duckdb.Error, match="onflict"):
        con.execute("COMMIT")
    assert other.execute("SELECT naira FROM trades WHERE trade = 0").fetchone() == (7,)
    other.close()
