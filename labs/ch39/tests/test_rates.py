"""The rates, each from its own day."""

import sys
from datetime import date
from decimal import Decimal
from pathlib import Path

import pytest

LAB = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(LAB / "dated"))

import commission  # noqa: E402


@pytest.fixture(autouse=True)
def rates(tmp_path, monkeypatch):
    file = tmp_path / "rates.csv"
    file.write_text("from_day,whom,percent\n2027-03-01,0031544,0.80\n2026-01-01,a branch,1.00\n2027-02-01,a branch,0.90\n", encoding="utf-8")
    monkeypatch.setattr(commission, "RATES", file)
    commission.rates.cache_clear()
    yield
    commission.rates.cache_clear()


@pytest.mark.parametrize(("day", "expected"), [
    (date(2027, 1, 31), "1.00"),
    (date(2027, 2, 1), "0.90"),
    (date(2028, 1, 1), "0.90"),
])
def test_the_last_rate_that_had_begun_counts(day, expected):
    assert commission.rate_on(day, "a branch") == Decimal(expected)


def test_before_an_agreement_begins_the_usual_rate_counts():
    assert commission.rate_on(date(2027, 2, 28), "0031544", "a branch") == Decimal("0.90")
    assert commission.rate_on(date(2027, 3, 1), "0031544", "a branch") == Decimal("0.80")


def test_a_day_without_any_rate_is_an_error_and_not_a_zero():
    with pytest.raises(ValueError, match="nobody has agreed on a rate for the app on 2027-01-04"):
        commission.rate_on(date(2027, 1, 4), "the app")
