"""Documents become tables, and a sheet becomes lines, without anything being lost or made up."""

import csv
import json
from decimal import Decimal
from pathlib import Path

import duckdb
import pytest

from check_facts import pages_of, verdict
from paths import profile
from read_sheet import figures
from round_trip import differences, rebuilt

LAB = Path(__file__).resolve().parents[1]
DOCUMENTS = json.loads((LAB / "data" / "disclosures.json").read_text(encoding="utf-8"))


@pytest.fixture
def tables(monkeypatch):
    """Return the lab's tables, filled from the documents."""
    monkeypatch.chdir(LAB)
    database = duckdb.connect()
    for name in ["tables.sql", "load.sql"]:
        database.execute((LAB / name).read_text(encoding="utf-8"))
    return database


def sheet(name="prices_sheet.csv"):
    with open(LAB / "data" / name, encoding="utf-8", newline="") as file:
        return list(csv.reader(file))


@pytest.mark.parametrize("table, elements", [
    ("company", len(DOCUMENTS)),
    ("director", sum(len(d.get("directors", [])) for d in DOCUMENTS)),
    ("dividend", sum(len(d.get("dividends", [])) for d in DOCUMENTS)),
])
def test_there_are_as_many_rows_as_there_were_elements(tables, table, elements):
    assert tables.execute(f"SELECT count(*) FROM {table}").fetchone() == (elements,)


def test_a_company_without_dividends_is_still_a_company(tables):
    without = "SELECT symbol FROM company WHERE symbol NOT IN (SELECT symbol FROM dividend) ORDER BY symbol"
    assert tables.execute(without).fetchall() == [("BETAOIL",), ("DELTAFOODS",)]


def test_only_what_we_know_about_is_lost_on_the_way(tables):
    lost = {sentence for d in DOCUMENTS for sentence in differences(d, rebuilt(tables, d["symbol"]))
            if sentence.endswith("is gone")}
    assert lost == {"tags is gone", "regulator is gone"}


def test_a_place_that_only_one_document_has_is_found():
    assert profile(DOCUMENTS)["regulator"] == (1, ["text"])


def test_every_figure_of_the_sheet_is_read_once():
    found = figures(sheet())
    assert len(found) == len({line[:3] for line in found}) == 4 * 6
    assert ("South", "Transport", "Jan 2026", Decimal("18.9"), True) in found
    assert sum(not is_final for *_, is_final in found) == 8


def test_a_cell_that_is_no_figure_stops_the_reader():
    with pytest.raises(ValueError, match="line 7, South, Apr 2026"):
        figures(sheet("prices_sheet_april.csv"))


def test_words_may_go_over_the_end_of_a_line():
    pages = pages_of("[page 3]\nIt paid a final\ndividend of 40.\n")
    assert verdict(pages, 3, "a final dividend of 40") == "found"
    assert verdict(pages, 3, "a final dividend of 45") == "NOT ON THAT PAGE"
