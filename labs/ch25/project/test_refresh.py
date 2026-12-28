"""Load a small list, then a newer one. This needs no data and no network."""

import json
import sys
from decimal import Decimal
from pathlib import Path

import duckdb
import pytest

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT / "src"))
import agree  # noqa: E402


def rate(number: int, day: str, central: float) -> dict:
    """Return one line of the list, in the bank's own form."""
    return {"id": number, "currency": "US DOLLAR", "ratedate": day,
            "buyingrate": f"{central - 0.5}", "centralrate": f"{central}", "sellingrate": f"{central + 0.5}"}


@pytest.fixture
def load(tmp_path, monkeypatch):
    """Return a function that lets a list in, loads it, and returns January's rates."""
    monkeypatch.chdir(tmp_path)
    database = duckdb.connect()
    for name in ["clients.sql", "trades.sql", "rates.sql", "published.sql"]:
        database.execute((PROJECT / "sql" / name).read_text(encoding="utf-8"))

    def arrive(*rates: dict) -> None:
        Path("list.json").write_text(json.dumps(rates), encoding="utf-8")
        assert agree.main(str(PROJECT / "agreements" / "cbn_history.json"), "list.json", "work/cbn_history.parquet") == 0

    def run(*rates: dict) -> list:
        arrive(*rates)
        database.execute((PROJECT / "sql" / "history.sql").read_text(encoding="utf-8"))
        return database.execute("SELECT rate_date::VARCHAR, central FROM fx_rate ORDER BY rate_date").fetchall()
    run.database, run.arrive = database, arrive
    return run


def look(load, *rates: dict) -> list:
    """Let a list arrive, do not load it, and return what checks/rates_that_changed.sql says about it."""
    load.arrive(*rates)
    return load.database.execute((PROJECT / "checks" / "rates_that_changed.sql").read_text(encoding="utf-8")).fetchall()


def test_loading_twice_is_the_same_as_once(load):
    days = [rate(1, "2026-01-26", 1465), rate(2, "2026-01-27", 1440)]
    assert load(*days) == load(*days) == [("2026-01-26", Decimal(1465)), ("2026-01-27", Decimal(1440))]


def test_a_corrected_rate_takes_the_place_of_the_old_one(load):
    load(rate(1, "2026-01-27", 1440))
    assert load(rate(1, "2026-01-27", 1444)) == [("2026-01-27", Decimal(1444))]


def test_a_second_rate_that_disagrees_takes_the_day_away(load):
    load(rate(1, "2026-01-26", 1465), rate(2, "2026-01-27", 1440))
    days = load(rate(1, "2026-01-26", 1465), rate(2, "2026-01-27", 1440), rate(3, "2026-01-27", 1644))
    assert days == [("2026-01-26", Decimal(1465))]


def test_a_rate_that_is_no_longer_on_the_list_is_shown_and_not_thrown_away(load):
    both = load(rate(1, "2026-01-26", 1465), rate(2, "2026-01-27", 1440))
    assert load(rate(1, "2026-01-26", 1465)) == both
    assert look(load, rate(1, "2026-01-26", 1465)) == [(2, "gone", "all", "2026-01-27 US DOLLAR 1440.0000", None)]


HERE = rate(1, "2026-01-27", 1440)
DIFFERENCES = {
    "nothing": ({}, []),
    "the day": ({"ratedate": "2026-01-28"}, [("rate_date", "2026-01-27", "2026-01-28")]),
    "the currency": ({"currency": "EURO"}, [("currency", "US DOLLAR", "EURO")]),
    "buying": ({"buyingrate": "1439"}, [("buying", "1439.5000", "1439.0000")]),
    "central": ({"centralrate": "1444"}, [("central", "1440.0000", "1444.0000")]),
    "selling": ({"sellingrate": "1441"}, [("selling", "1440.5000", "1441.0000")]),
}


@pytest.mark.parametrize("field", DIFFERENCES)
def test_a_look_before_the_load_shows_every_correction(load, field):
    load(HERE)
    change, expected = DIFFERENCES[field]
    assert look(load, HERE | change) == [(1, "corrected", *difference) for difference in expected]


def test_a_look_before_the_load_shows_what_is_new_and_changes_nothing(load):
    before = load(HERE)
    assert look(load, HERE, rate(2, "2026-01-28", 1441)) == [(2, "new", "all", None, "2026-01-28 US DOLLAR 1441.0000")]
    assert load.database.execute("SELECT count(*) FROM published").fetchone() == (1,)
    assert load(HERE) == before
