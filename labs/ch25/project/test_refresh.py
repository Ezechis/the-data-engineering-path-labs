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

    def run(*rates: dict) -> list:
        Path("list.json").write_text(json.dumps(rates), encoding="utf-8")
        assert agree.main(str(PROJECT / "agreements" / "cbn_history.json"), "list.json", "work/cbn_history.parquet") == 0
        database.execute((PROJECT / "sql" / "history.sql").read_text(encoding="utf-8"))
        return database.execute("SELECT rate_date::VARCHAR, central FROM fx_rate ORDER BY rate_date").fetchall()
    run.database = database
    return run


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
    question = (PROJECT / "checks" / "rates_that_changed.sql").read_text(encoding="utf-8")
    assert [(row[0], row[-1]) for row in load.database.execute(question).fetchall()] == [(2, "gone")]
