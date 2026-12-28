"""Lab 10, Part B: a page that asks you to sign in is not a file of rates."""

import pytest
from test_fetcher import MONDAY

from fetcher import FetchError, Settings, download_day


def test_a_sign_in_page_is_not_saved(site, tmp_path):
    with pytest.raises(FetchError, match="does not begin with the headings"):
        download_day(MONDAY, Settings(f"{site}/welcome"), tmp_path)
    assert list(tmp_path.iterdir()) == []
