"""A publisher of its own for each test."""

import pytest
from publisher import open_in_background


@pytest.fixture
def site():
    """Open a publisher, give the test its address, and close it afterwards."""
    publisher = open_in_background()
    yield f"http://127.0.0.1:{publisher.server_port}"
    publisher.shutdown()
    publisher.server_close()
