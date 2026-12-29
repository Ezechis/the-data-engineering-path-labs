from datetime import date
from decimal import Decimal

from commission import Trade
from month import by_branch


def test_a_month_has_its_own_trades_and_the_app_has_a_name():
    trades = [
        Trade(date(2026, 12, 31), "0004127", "Lagos", Decimal(700_000)),
        Trade(date(2027, 1, 4), "0004127", "Lagos", Decimal(100_000)),
        Trade(date(2027, 1, 29), "0013350", "Lagos", Decimal(200_000)),
        Trade(date(2027, 1, 29), "0087201", "", Decimal(100_000)),
    ]
    assert by_branch(trades, "2027-01") == {"Lagos": Decimal(3_000), "The app": Decimal(500)}
