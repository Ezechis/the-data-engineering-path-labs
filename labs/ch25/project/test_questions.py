"""Every report has a first line and a check, and passes that check on nasty rows."""

import sys
from pathlib import Path

import duckdb
import pytest

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT / "src"))
import check_answers  # noqa: E402

FILES = sorted([*(PROJECT / "reports").glob("*.sql"), *(PROJECT / "checks").glob("*.sql")])


@pytest.fixture
def nasty():
    """Return the project's tables with two trades on one day, a day without a rate, and a second currency."""
    database = duckdb.connect()
    for name in ["clients.sql", "trades.sql", "orders.sql", "rates.sql", "published.sql", "inflation.sql", "prices.sql",
                 "views.sql"]:
        database.execute((PROJECT / "sql" / name).read_text(encoding="utf-8"))
    database.execute("""
        INSERT INTO clients VALUES ('0004127', 'Adaeze Obi', 'Lagos', 2);
        INSERT INTO securities VALUES ('BETAOIL', 'Beta Oil Plc', NULL);
        INSERT INTO trades VALUES ('T-1', '2026-01-19', '0004127', 'BETAOIL', 'BUY', 100, 97.00),
                                  ('T-2', '2026-01-19', '0004127', 'BETAOIL', 'BUY', 100, 97.00),
                                  ('T-3', '2026-01-20', '0004127', 'BETAOIL', 'SELL', 200, 97.00);
        INSERT INTO published VALUES (1, '2026-01-19', 'US DOLLAR', 1449, 1450, 1451),
                                     (2, '2026-01-19', 'US DOLLAR', 1449, 1450, 1451),
                                     (3, '2026-01-19', 'EURO', 1689, 1690, 1691);
        INSERT INTO fx_rate SELECT * FROM rate_once;
        INSERT INTO inflation VALUES ('2025-01-01', 'all items', 'a year before', 27.61),
                                     ('2025-01-01', 'food', 'a year before', 29.63),
                                     ('2025-02-01', 'all items', 'a year before', 25.00),
                                     ('2025-02-01', 'food', 'a year before', 25.00),
                                     ('2026-01-01', 'all items', 'a year before', 15.10),
                                     ('2026-01-01', 'food', 'a year before', 8.89),
                                     ('2026-01-01', 'food', 'twelve months', 20.00);
        INSERT INTO prices VALUES ('2026-01-19', 'BETAOIL', 96.00, 97.10, 1.15, 200, 19420.00);
    """)
    return database


@pytest.mark.parametrize("path", FILES, ids=lambda path: path.name)
def test_the_first_line_says_what_the_file_answers(path):
    assert path.read_text(encoding="utf-8").startswith("-- "), "begin with a comment: which question, and what is one row?"


def test_every_report_has_a_check():
    assert {path.name for path in (PROJECT / "reports").glob("*.sql")} == set(check_answers.QUESTIONS)


@pytest.mark.parametrize("name", check_answers.QUESTIONS)
def test_every_report_passes_its_check_on_nasty_rows(nasty, name):
    assert check_answers.of_every_report(nasty)[name] == []


def test_the_check_sees_a_repeat(nasty):
    assert check_answers.faults(nasty, "SELECT * FROM published", "rate_date, currency") == [
        "rate_date, currency comes more than once in 1 cases"]


def test_the_check_sees_a_lost_trade_behind_a_right_total(nasty):
    report = "SELECT 'T-1' AS trade_id, 9700 AS naira UNION ALL SELECT 'T-1', 9700 UNION ALL SELECT 'T-3', 19400"
    assert check_answers.faults(nasty, report, "trade_id", [], check_answers.NAIRA, check_answers.EVERY_TRADE) == [
        "trade_id comes more than once in 1 cases", "trade_id is missing in 1 cases"]
