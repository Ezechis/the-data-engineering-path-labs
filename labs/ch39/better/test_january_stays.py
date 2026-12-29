from datetime import date
from decimal import Decimal

import pytest
from commission import Trade, commission


@pytest.mark.parametrize(("day", "expected"), [(date(2027, 1, 29), "1000.00"), (date(2027, 2, 1), "900.00")])
def test_a_trade_costs_what_was_agreed_on_its_day(day, expected):
    """On Monday 1 February 2027, January's page had another rate in it, and nobody had touched January."""
    assert commission(Trade(day, "0004127", "Lagos", Decimal(100_000))) == Decimal(expected)
