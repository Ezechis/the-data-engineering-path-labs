"""Load a small list of inflation figures. This needs no data and no network."""

import json
import sys
from decimal import Decimal
from pathlib import Path

import duckdb
import pytest

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT / "src"))
import agree  # noqa: E402
HEADINGS = ["allItemsYearOn", "allItemsAverage", "foodYearOn", "foodAverage",
            "allItemsLessFrmProdYearOn", "allItemsLessFrmProdAverage",
            "allItemsLessFrmProdAndEnergyYearOn", "allItemsLessFrmProdAndEnergyAvg"]


def month(number: int, **figures: str) -> dict:
    """Return one record of the list, in the bank's own form. Every figure is 9.99, unless you say otherwise."""
    return {"id": number, "tyear": 2026, "tmonth": number, "period": f"month {number}"} | dict.fromkeys(HEADINGS, "9.99") | figures


@pytest.fixture
def load(tmp_path, monkeypatch):
    """Return a function that lets a list in, loads it, and returns the database."""
    monkeypatch.chdir(tmp_path)
    database = duckdb.connect()
    database.execute((PROJECT / "sql" / "inflation.sql").read_text(encoding="utf-8"))

    def run(*months: dict):
        Path("list.json").write_text(json.dumps(months), encoding="utf-8")
        assert agree.main(str(PROJECT / "agreements" / "cbn_inflation.json"), "list.json", "work/cbn_inflation.parquet") == 0
        database.execute((PROJECT / "sql" / "load_inflation.sql").read_text(encoding="utf-8"))
        return database
    return run


def test_every_figure_becomes_one_row(load):
    assert load(month(1), month(2)).execute("SELECT count(*) FROM inflation").fetchone() == (16,)


def test_a_figure_stands_beside_its_month_and_its_basket(load):
    database = load(month(1), month(2, foodYearOn="-3.70"))
    found = database.execute("SELECT month::VARCHAR, basket, compared_with FROM inflation WHERE percent = -3.70").fetchall()
    assert found == [("2026-02-01", "food", "a year before")]


def test_an_old_month_that_was_worked_out_again_takes_the_new_figure(load):
    load(month(1, allItemsYearOn="24.48"))
    database = load(month(1, allItemsYearOn="27.61"))
    assert database.execute("SELECT max(percent) FROM inflation").fetchone() == (Decimal("27.61"),)


def test_a_heading_that_nobody_has_agreed_to_is_told_and_stays_behind(load, capsys):
    database = load(month(1, transportYearOn="12.00"))
    assert "transportYearOn is new" in capsys.readouterr().out
    assert database.execute("SELECT count(*) FROM inflation").fetchone() == (8,)
