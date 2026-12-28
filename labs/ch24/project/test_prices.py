"""Read small price lists. This needs no data and no network."""

import csv
import sys
from decimal import Decimal
from pathlib import Path

import duckdb
import pytest

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT / "src"))
import read_prices  # noqa: E402
from amounts import read_amount  # noqa: E402

GOOD = ["BETAOIL", "96.90", "97.80", "0.93", "1,000", "97.80"]
QUIET = ["HOTELCO", "18.48", "-", "-", "-", "-"]
SWAPPED = ["BETAOIL", "96.05", "79.30", "1.30", "51,500", "5,010.95"]


@pytest.fixture
def price_list(tmp_path):
    """Return a function that writes a price list and gives back its path."""
    def write(day, title, *lines):
        path = tmp_path / f"{day}.csv"
        with open(path, "w", encoding="utf-8", newline="") as file:
            csv.writer(file).writerows([["Daily Price List", title], read_prices.HEADINGS, *lines])
        return path
    return write


@pytest.mark.parametrize("dash", ["-", "\u2013", "\u2014"])
def test_a_dash_is_no_value_and_not_a_zero(dash):
    assert read_amount(dash) is None


@pytest.mark.parametrize("written", ["1.548,20", "1,23,000", "7.5O", "n.a."])
def test_what_does_not_fit_is_refused(written):
    with pytest.raises(ValueError):
        read_amount(written)


def test_accepted_and_refused_are_all_the_lines(price_list):
    accepted, refused = read_prices.read_list(price_list("2026-01-28", "28/01/2026", GOOD, QUIET, SWAPPED))
    assert (len(accepted), len(refused)) == (2, 1)
    assert "is not 1.30 per cent" in str(refused[0][-1])


def test_a_list_with_another_day_in_its_title_is_refused(price_list):
    with pytest.raises(ValueError, match="the title says 2026-01-27"):
        read_prices.read_list(price_list("2026-01-28", "27/01/2026", GOOD))


def test_what_was_read_fits_into_the_table(price_list, tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)
    assert read_prices.main("work", price_list("2026-01-28", "28/01/2026", GOOD, QUIET)) == 0
    database = duckdb.connect()
    for name in "prices.sql", "load_prices.sql", "load_prices.sql":
        database.execute((PROJECT / "sql" / name).read_text(encoding="utf-8"))
    assert database.execute("SELECT symbol, close, volume, value_ngn FROM prices ORDER BY symbol").fetchall() == [
        ("BETAOIL", Decimal("97.80"), 1000, Decimal("97800.00")), ("HOTELCO", None, 0, Decimal("0.00"))]
