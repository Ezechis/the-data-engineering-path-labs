"""Tests for ratesparser.  Run them with:  python3 -m pytest -q"""

from dataclasses import FrozenInstanceError
from datetime import date
from decimal import Decimal
from pathlib import Path

import pytest

from ratesparser import RateRow, RatesError, average, central_rates, only_currency, read_rates
from ratesparser.__main__ import main

HEADINGS = "rate_date,currency,buying,central,selling"
MONDAY = "2025-01-13,US DOLLAR,1545.70,1546.20,1546.70"
TUESDAY = "2025-01-14,US DOLLAR,1546.85,1547.35,1547.85"
WEDNESDAY = "2025-01-15,US DOLLAR,1547.70,1548.20,1548.70"


def write_file(folder: Path, *lines: str) -> Path:
    """Write a small file of rates for one test, and return its path."""
    path = folder / "rates.csv"
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return path


def test_a_good_row_becomes_exact_values(tmp_path):
    rows = read_rates(write_file(tmp_path, HEADINGS, WEDNESDAY))
    assert rows == [
        RateRow(
            date(2025, 1, 15), "US DOLLAR",
            Decimal("1547.70"), Decimal("1548.20"), Decimal("1548.70"),
        )
    ]


def test_the_average_uses_every_rate(tmp_path):
    rows = read_rates(write_file(tmp_path, HEADINGS, MONDAY, TUESDAY, WEDNESDAY))
    rates = central_rates(rows)["US DOLLAR"]
    assert len(rates) == 3
    assert average(rates) == Decimal("1547.25")


def test_a_file_saved_by_a_spreadsheet_gives_the_same_rows(tmp_path):
    plain = write_file(tmp_path, HEADINGS, MONDAY, TUESDAY)
    saved = tmp_path / "saved.csv"
    saved.write_text(plain.read_text(encoding="utf-8"), encoding="utf-8-sig", newline="\r\n")
    assert read_rates(saved) == read_rates(plain)


@pytest.mark.parametrize("bad", ["n/a", "1,547.70", "", "-5", "0", "NaN", "Infinity"])
def test_a_bad_number_is_refused(tmp_path, bad):
    path = write_file(tmp_path, HEADINGS, f'2025-01-15,US DOLLAR,"{bad}",1548.20,1548.70')
    with pytest.raises(RatesError, match="line 2: buying"):
        read_rates(path)


def test_a_missing_field_is_refused(tmp_path):
    path = write_file(tmp_path, HEADINGS, MONDAY, "2025-01-14,US DOLLAR,1546.85,1547.35")
    with pytest.raises(RatesError, match="line 3: expected 5 fields, found 4"):
        read_rates(path)


def test_rates_in_the_wrong_order_are_refused(tmp_path):
    path = write_file(tmp_path, HEADINGS, "2025-01-15,US DOLLAR,1548.70,1548.20,1547.70")
    with pytest.raises(RatesError, match="not in rising order"):
        read_rates(path)


def test_a_date_written_another_way_is_refused(tmp_path):
    path = write_file(tmp_path, HEADINGS, "15/01/2025,US DOLLAR,1547.70,1548.20,1548.70")
    with pytest.raises(RatesError, match="is not like 2025-01-13"):
        read_rates(path)


def test_other_headings_are_refused(tmp_path):
    path = write_file(tmp_path, "date,currency,buy,mid,sell", MONDAY)
    with pytest.raises(RatesError, match="line 1: the headings are"):
        read_rates(path)


def test_a_file_with_no_rates_is_refused(tmp_path):
    with pytest.raises(RatesError, match="headings and no rates"):
        read_rates(write_file(tmp_path, HEADINGS))


def test_names_are_tidied(tmp_path):
    rows = read_rates(write_file(tmp_path, HEADINGS, "2025-01-15, us dollar ,1547.70,1548.20,1548.70"))
    assert only_currency(rows, "US Dollar") == rows


def test_a_row_cannot_be_changed(tmp_path):
    row = read_rates(write_file(tmp_path, HEADINGS, MONDAY))[0]
    with pytest.raises(FrozenInstanceError):
        row.central = Decimal("1500.00")


def test_the_command_says_whether_it_worked(tmp_path, capsys):
    good = write_file(tmp_path, HEADINGS, MONDAY, TUESDAY)
    assert main([str(good)]) == 0
    assert "2 rates, average 1546.7750" in capsys.readouterr().out
    assert main([str(good), "--currency", "NAIRA"]) == 1
    assert "there are no rates for NAIRA" in capsys.readouterr().err
    assert main([str(tmp_path / "missing.csv")]) == 1
