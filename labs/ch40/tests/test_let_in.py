"""Do the checks ring when they should, and does every row end where it belongs? The lists are small, and made by hand."""

from datetime import date

import duckdb
import let_in
import pytest
from look import all_checks, look

TODAY, BEFORE = date(2027, 2, 2), date(2027, 2, 1)


@pytest.fixture
def database():
    """Three companies, two good lists, and the tables that let_in.py needs."""
    with duckdb.connect() as made:
        made.execute("CREATE TABLE came (day DATE, symbol VARCHAR, before DECIMAL(12,2), close DECIMAL(12,2), shares BIGINT, deals BIGINT, naira DECIMAL(18,2))")
        made.execute("CREATE TABLE companies AS SELECT * FROM (VALUES ('A', 'Food'), ('B', 'Food'), ('C', 'Banks'), ('D', 'Banks')) AS v (symbol, sector)")
        made.execute("CREATE TABLE totals AS SELECT DATE '2027-02-02' AS day, 10 AS deals")
        made.execute("CREATE TABLE ours AS SELECT DATE '2027-02-02' AS day, 'A' AS symbol, 10.05::DECIMAL(12,2) AS price_ngn")
        for symbol in "ABCD":
            made.execute("INSERT INTO came VALUES (?, ?, 9.90, 10.00, 0, 0, 0), (?, ?, 10.00, 10.10, 500000, ?, 5000000)",
                         [BEFORE, symbol, TODAY, symbol, 4 if symbol == "A" else 2])
        made.execute(let_in.TABLES)
        yield made


def ringing(database) -> list[str]:
    """Return the numbers of the checks that ring today."""
    return sorted({finding.check.name[:2] for finding in look(database, all_checks(), TODAY)})


def test_a_good_list_is_quiet(database):
    assert ringing(database) == []


@pytest.mark.parametrize(("damage", "expected"), [
    ("DELETE FROM came WHERE day = '2027-02-02'", ["01"]),
    ("DELETE FROM came WHERE day = '2027-02-02' AND symbol = 'D'", ["02", "06"]),
    ("INSERT INTO came SELECT * FROM came WHERE day = '2027-02-02' AND symbol = 'C'", ["03"]),
    ("UPDATE came SET naira = NULL WHERE day = '2027-02-02' AND symbol = 'B'", ["04"]),
    ("UPDATE came SET close = 1010 WHERE day = '2027-02-02' AND symbol = 'B'", ["05"]),
    ("UPDATE came SET shares = 0, deals = 0 WHERE day = '2027-02-02'", ["06"]),
    ("UPDATE came SET close = 10.60 WHERE day = '2027-02-02' AND symbol = 'A'", ["07"]),
    ("UPDATE came SET close = 10.20 WHERE day = '2027-02-01' AND symbol = 'C'", ["08"]),
])
def test_each_check_rings_for_its_own_accident(database, damage, expected):
    database.execute(damage)
    assert ringing(database) == expected


def evening(database, decisions=None) -> str:
    """Let today's list in."""
    return let_in.one_evening(database, all_checks(), TODAY, decisions or {})


def many(database, table: str) -> int:
    """Count the rows of a table."""
    return database.execute(f"SELECT count(*) FROM {table}").fetchone()[0]


def test_one_doubtful_row_does_not_stop_the_others(database):
    database.execute("UPDATE came SET close = 1010 WHERE day = '2027-02-02' AND symbol = 'B'")
    assert evening(database) == "let in, not all"
    assert (many(database, "prices"), many(database, "aside")) == (3, 1)


def test_three_doubtful_rows_stop_the_list(database):
    database.execute("UPDATE came SET naira = NULL WHERE day = '2027-02-02' AND symbol <> 'A'")
    assert evening(database) == "held back"
    assert (many(database, "prices"), many(database, "aside")) == (0, 0)


def test_what_a_person_has_decided_is_let_in_and_remembered(database):
    database.execute("UPDATE came SET close = 1010 WHERE day = '2027-02-02' AND symbol = 'B'")
    decided = {(TODAY, "B"): {"close": "10.10", "why": "a point slipped"}}
    assert evening(database, decided) == "let in"
    assert evening(database, decided) == "let in"
    assert many(database, "prices") == 4
    assert database.execute("SELECT close, settled FROM aside").fetchall()[0][1] == "a point slipped"


def test_the_same_evening_twice_is_the_same_evening(database):
    evening(database)
    evening(database)
    assert (many(database, "prices"), many(database, "evenings")) == (4, 1)
