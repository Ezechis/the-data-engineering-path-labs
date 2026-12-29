"""The rules about keys hold, and docs/tables.md knows every table."""

import re
from pathlib import Path

import duckdb
import pytest

PROJECT = Path(__file__).resolve().parents[1]


@pytest.fixture
def tables():
    """Return a database with all the project's tables and views, and nothing in them."""
    database = duckdb.connect()
    for name in ["clients.sql", "trades.sql", "branches.sql", "holdings.sql", "slips.sql", "orders.sql", "rates.sql", "published.sql",
                 "inflation.sql", "prices.sql", "answers_in.sql", "views.sql"]:
        database.execute((PROJECT / "sql" / name).read_text(encoding="utf-8"))
    return database


@pytest.mark.parametrize("number", ["4127", "00041270", "000412O", " 004127", ""])
def test_a_client_number_has_seven_digits(tables, number):
    with pytest.raises(duckdb.ConstraintException):
        tables.execute("INSERT INTO clients VALUES (?, 'Adaeze Obi', 'Lagos', 2)", [number])


def test_the_design_page_knows_every_table_and_no_other(tables):
    page = (PROJECT / "docs" / "tables.md").read_text(encoding="utf-8")
    described = set(re.findall(r"^\| `(\w+)` \|", page, flags=re.MULTILINE))
    real = {name for (name,) in tables.execute("SELECT table_name FROM information_schema.tables").fetchall()}
    ours = {path.stem for path in (PROJECT / "models").glob("*.sql")}
    assert described == real | ours | {"client_history"}
