"""Do the tables keep their rules, and do they still answer Chapter 5's question?"""

from pathlib import Path

import duckdb
import pytest

LAB = Path(__file__).resolve().parents[1]


def fresh_database():
    """Return a new database in memory, with the tables made and filled."""
    database = duckdb.connect()
    for name in ["clients.sql", "trades.sql", "load.sql"]:
        database.execute((LAB / name).read_text(encoding="utf-8"))
    return database


@pytest.mark.parametrize("question, expected", [
    ("SELECT count(*) FROM clients", 9),
    ("SELECT count(*) FROM securities", 5),
    ("SELECT count(*) FROM trades", 24),
])
def test_every_row_arrived(question, expected):
    assert fresh_database().execute(question).fetchone() == (expected,)


def test_every_trade_finds_one_client():
    found = fresh_database().execute("""
        SELECT count(*)
        FROM trades AS t
        JOIN clients AS c ON c.client_no = t.client_no
    """).fetchone()
    assert found == (24,)


def test_the_list_has_the_four_clients_of_chapter_5():
    rows = fresh_database().execute("""
        SELECT DISTINCT c.client_no, c.name
        FROM trades AS t
        JOIN clients AS c ON c.client_no = t.client_no
        WHERE t.symbol = 'DELTAFOODS' AND t.side = 'BUY' AND t.quantity >= 5000
        ORDER BY c.client_no
    """).fetchall()
    assert rows == [
        ("0004127", "Adaeze Obi"),
        ("0020981", "Harmattan Logistics Ltd"),
        ("0031544", "Halima Yusuf"),
        ("0052216", "Kola Bello"),
    ]


@pytest.mark.parametrize("change, reason", [
    ("INSERT INTO clients VALUES ('0013350', 'Bola Ade', 'Lagos', 1)", "Duplicate key"),
    ("INSERT INTO clients VALUES ('0091408', NULL, 'Lagos', 1)", "NOT NULL"),
    ("INSERT INTO clients VALUES ('0091408', 'Bola Ade', 'Lagos', 7)", "CHECK"),
    ("INSERT INTO trades VALUES ('T-1025', '2026-02-02', '0099999', 'BETAOIL', 'BUY', 100, 98.20)",
     "foreign key"),
    ("DELETE FROM clients WHERE client_no = '0004127'", "foreign key"),
])
def test_a_change_that_breaks_a_rule_is_refused(change, reason):
    with pytest.raises(duckdb.ConstraintException, match=reason):
        fresh_database().execute(change)
