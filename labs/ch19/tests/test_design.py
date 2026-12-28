"""Nothing is lost on the way from the sheet to the tables, and the rules hold."""

from pathlib import Path

import duckdb
import pytest

LAB = Path(__file__).resolve().parents[1]


@pytest.fixture
def firm(monkeypatch):
    """Return a new database in memory, with the sheet and the five tables."""
    monkeypatch.chdir(LAB)
    database = duckdb.connect()
    for name in ["sheet.sql", "design.sql", "fill.sql"]:
        database.execute(Path(name).read_text(encoding="utf-8"))
    return database


def test_every_line_of_the_sheet_can_be_put_together_again(firm):
    columns = "line, trade_date, client, broker, symbol, side, quantity, price_ngn"
    lost = f"SELECT {columns} FROM sheet EXCEPT SELECT {columns} FROM sheet_again"
    made_up = f"SELECT {columns} FROM sheet_again EXCEPT SELECT {columns} FROM sheet"
    assert firm.execute(lost).fetchall() == firm.execute(made_up).fetchall() == []


@pytest.mark.parametrize("table, key", [
    ("brokers", "name"), ("clients", "name"), ("securities", "company"), ("client_emails", "email"),
])
def test_each_fact_is_written_once(firm, table, key):
    everything, different = firm.execute(f"SELECT count(*), count(DISTINCT {key}) FROM {table}").fetchone()
    assert everything == different > 0


@pytest.mark.parametrize("row", [
    "clients VALUES ('30006', 'Tari Ebi', 'Yenagoa')",
    "clients VALUES ('030000O', 'Tari Ebi', 'Yenagoa')",
    "securities VALUES ('BETA', 'Beta Oil Plc')",
    "client_emails VALUES ('0300004', 'musa@example.org, musa2@example.org')",
    "client_emails VALUES ('0300004', 'not an address')",
    "trades VALUES ('K-0019', '2025-12-19', '0300009', 1, 'BETAOIL', 'BUY', 100, 96.50)",
])
def test_a_row_that_breaks_a_rule_is_refused(firm, row):
    with pytest.raises(duckdb.ConstraintException):
        firm.execute(f"INSERT INTO {row}")
