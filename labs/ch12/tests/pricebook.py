"""Lab 12, Part B. Does your pricebook.sql keep the trader's rules, and no others?

    python3 -m pytest -q tests/pricebook.py
"""

from pathlib import Path

import duckdb
import pytest

LAB = Path(__file__).resolve().parents[1]


def price_book():
    """Return your two tables, with the trader's two items and three prices in them."""
    database = duckdb.connect()
    database.execute((LAB / "pricebook.sql").read_text(encoding="utf-8"))
    database.execute("""
        INSERT INTO items (item_id, name, unit) VALUES
            ('G1', 'White garri', 'Paint bucket'),
            ('G2', 'Yellow garri', 'Paint bucket');
        INSERT INTO prices (price_date, item_id, price_ngn) VALUES
            ('2026-01-12', 'G1', 2800),
            ('2026-01-12', 'G2', 3100),
            ('2026-01-13', 'G1', 2900);
    """)
    return database


ADD_PRICE = "INSERT INTO prices (price_date, item_id, price_ngn) VALUES "


@pytest.mark.parametrize("change", [
    ADD_PRICE + "('2026-01-12', 'G1', 2750)",
    ADD_PRICE + "('2026-01-13', 'G9', 2750)",
    ADD_PRICE + "('2026-01-13', 'G2', NULL)",
    ADD_PRICE + "('2026-01-13', 'G2', 0)",
    "INSERT INTO items (item_id, name, unit) VALUES ('G2', 'Rice', 'Paint bucket')",
    "INSERT INTO items (item_id, name, unit) VALUES ('R1', 'Rice', NULL)",
])
def test_these_are_refused(change):
    with pytest.raises(duckdb.ConstraintException):
        price_book().execute(change)


@pytest.mark.parametrize("change", [
    ADD_PRICE + "('2026-01-13', 'G2', 2900)",
    ADD_PRICE + "('2026-01-14', 'G1', 2900)",
    "INSERT INTO items (item_id, name, unit) VALUES ('G3', 'White garri', 'Bag')",
])
def test_these_are_allowed(change):
    price_book().execute(change)
