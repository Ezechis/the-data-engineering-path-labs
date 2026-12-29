from datetime import date
from decimal import Decimal

from commission import IN_THE_APP, USUAL, Trade, commission

FRIDAY = date(2027, 1, 15)


def test_in_a_branch_it_is_the_usual_rate():
    trade = Trade(FRIDAY, "0004127", "Lagos", Decimal(200_000))
    assert commission(trade) == 200_000 * USUAL / 100


def test_in_the_app_it_is_the_rate_of_the_app():
    trade = Trade(FRIDAY, "0087201", "", Decimal(200_000))
    assert commission(trade) == 200_000 * IN_THE_APP / 100
