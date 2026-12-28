"""One small database for all tests, with a diary that nobody has tidied."""

import duck_diary
import pytest


@pytest.fixture(scope="session")
def shop():
    """Return DuckDB's diary, and where each commit ends in it."""
    return duck_diary.make_shop()
