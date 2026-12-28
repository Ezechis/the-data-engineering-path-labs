"""The test for Part B of Lab 9: the same currency twice on one day."""

import pytest
from test_ratesparser import HEADINGS, MONDAY, TUESDAY, write_file

from ratesparser import RatesError, read_rates


def test_the_same_currency_twice_in_a_day_is_refused(tmp_path):
    path = write_file(tmp_path, HEADINGS, MONDAY, TUESDAY, MONDAY)
    with pytest.raises(RatesError, match="line 4: US DOLLAR is there twice"):
        read_rates(path)
