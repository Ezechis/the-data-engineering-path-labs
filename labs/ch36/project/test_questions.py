"""Every report has a first line and a check, and passes that check on nasty rows."""

import shutil
import sys
from pathlib import Path

import duckdb
import pytest
from star import PLACE, make_the_star

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT / "src"))
import check_answers  # noqa: E402

FILES = sorted([*(PROJECT / "reports").glob("*.sql"), *(PROJECT / "checks").glob("*.sql")])


@pytest.fixture(scope="module")
def made_once(tmp_path_factory):
    """Make the project's tables with two trades on one day, a day without a rate, and a second currency."""
    folder = tmp_path_factory.mktemp("nasty")
    (folder / "work").mkdir()
    database = duckdb.connect(folder / PLACE)
    for name in ["clients.sql", "trades.sql", "branches.sql", "holdings.sql", "slips.sql", "orders.sql", "rates.sql", "published.sql",
                 "inflation.sql", "prices.sql", "views.sql"]:
        database.execute((PROJECT / "sql" / name).read_text(encoding="utf-8"))
    database.execute("""
        INSERT INTO clients VALUES ('0004127', 'Adaeze Obi', 'Lagos', 2);
        INSERT INTO securities VALUES ('BETAOIL', 'Beta Oil Plc', NULL);
        INSERT INTO trades VALUES ('T-1', '2026-01-19', '0004127', 'BETAOIL', 'BUY', 100, 97.00),
                                  ('T-2', '2026-01-19', '0004127', 'BETAOIL', 'BUY', 100, 97.00),
                                  ('T-3', '2026-01-20', '0004127', 'BETAOIL', 'SELL', 200, 97.00);
        INSERT INTO branches VALUES ('LAG', 'Lagos');
        INSERT INTO trade_branch VALUES ('T-1', 'LAG'), ('T-2', 'LAG');
        INSERT INTO contract_notes VALUES ('N-1', 'T-1', '2026-01-20', 970.00), ('N-2', 'T-1', '2026-01-21', 97.00),
                                          ('N-3', 'T-3', '2026-01-21', 48.50);
        INSERT INTO public_holidays VALUES ('2026-01-01', 'New Year''s Day');
        INSERT INTO opening_holdings VALUES ('0004127', 'BETAOIL', 500);
        INSERT INTO month_ends VALUES ('2026-01-30', 'BETAOIL', 97.50);
        CREATE TABLE client_history AS FROM (VALUES
            ('0004127', 'Adaeze Obi', 'Lagos', 2, DATE '2026-01-01', DATE '2026-01-20'),
            ('0004127', 'Adaeze Obi', 'Abuja', 2, DATE '2026-01-20', DATE '9999-12-31'))
            AS h (client_no, name, city, risk_profile, valid_from, valid_until);
        INSERT INTO published VALUES (4, '2025-01-20', 'US DOLLAR', 1549, 1550, 1551),
                                     (1, '2026-01-19', 'US DOLLAR', 1449, 1450, 1451),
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
    database.close()
    made = make_the_star(folder)
    assert made.returncode == 0, made.stdout
    return folder / PLACE


@pytest.fixture
def nasty(made_once, tmp_path):
    """Give each test a copy of its own."""
    with duckdb.connect(shutil.copy(made_once, tmp_path)) as database:
        yield database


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


def test_a_second_note_counts_and_the_first_one_does_not(nasty):
    rows = nasty.execute("SELECT trade_id, branch, commission_ngn::VARCHAR FROM trade_report ORDER BY trade_id").fetchall()
    assert rows == [("T-1", "Lagos", "97.00"), ("T-2", "Lagos", None), ("T-3", "The app", "48.50")]


def test_a_trade_belongs_to_the_city_in_which_the_client_lived_on_that_day(nasty):
    cities = nasty.execute(check_answers.text_of("cities.sql")).fetchall()
    assert [(city, was and int(was), now and int(now)) for city, was, now in cities] == [
        ("Abuja", 19400, 38800), ("Lagos", 19400, None)]


def years(*dollars: str) -> str:
    """Return a report with one row for each year, and the rate that it has."""
    return "SELECT * FROM (VALUES " + ", ".join(f"({2020 + n}, {d})" for n, d in enumerate(dollars)) + ") AS t(year, dollar)"


def test_a_blank_that_is_allowed_is_counted_and_is_no_fault(nasty):
    assert check_answers.faults(nasty, years("1", "NULL", "3", "NULL"), "year") == []
    assert check_answers.blanks(nasty, years("1", "NULL", "3", "NULL")) == ["dollar is blank in 2 of 4 rows"]
    assert check_answers.blanks(nasty, years("1", "2")) == []


def test_a_column_with_nothing_in_it_is_a_fault(nasty):
    assert check_answers.faults(nasty, years("NULL", "NULL"), "year") == ["dollar is blank in every row"]


def test_a_gap_is_mentioned_under_nothing_found():
    assert [line.split(maxsplit=1)[-1] for line in check_answers.lines("a.sql", [], [])] == ["nothing found"]
    assert check_answers.lines("a.sql", [], ["b is blank in 1 of 2 rows"])[1].strip() == "b is blank in 1 of 2 rows"
    assert "there are no rows" in check_answers.lines("a.sql", ["there are no rows"], [])[0]
