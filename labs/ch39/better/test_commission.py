from datetime import date
from decimal import Decimal

import pytest
from commission import Trade, commission

FRIDAY = date(2027, 1, 15)


@pytest.mark.parametrize(("client_no", "branch", "naira", "expected"), [
    ("0004127", "Lagos", "200000", "2000.00"),          # in a branch, one per cent
    ("0087201", "", "200000", "1000.00"),               # in the app, half of that
    ("0020981", "Kano", "200000", "500.00"),            # Harmattan has an agreement
    ("0020981", "", "200000", "500.00"),                # and it has it in the app too
])
def test_the_commission_is_what_the_agreement_says(client_no, branch, naira, expected):
    assert commission(Trade(FRIDAY, client_no, branch, Decimal(naira))) == Decimal(expected)
