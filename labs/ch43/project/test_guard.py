"""Go to the guarded depot with the right key, the wrong key, an old key and none."""

from pathlib import Path
from threading import Thread
from time import time

import guard
import pytest
from visitor import Visitor


@pytest.fixture
def door(tmp_path, monkeypatch):
    """Open a depot with a guard. Return its address, and a way to take a card into the hand."""
    ours = guard.open_guarded(tmp_path / "depot", Path("rights"), port=0)
    Thread(target=ours.serve_forever, daemon=True).start()

    def hold(card: str, until: float = 0.0) -> str:
        monkeypatch.setenv("DEPOT_KEY", ours.RequestHandlerClass.key(card, int(until or time() + 60)))
        return f"http://127.0.0.1:{ours.server_port}"

    yield hold
    ours.shutdown()
    ours.server_close()


def test_the_sender_adds_and_fetches_and_cannot_delete(door):
    copy = Visitor("naija-second-copy", door("sender"))
    copy.put("raw/a.csv", b"one")
    assert (copy.get("raw/a.csv"), copy.names()) == (b"one", ["raw/a.csv"])
    with pytest.raises(SystemExit, match="never.json, NobodyDeletes"):
        copy.delete("raw/a.csv")
    assert copy.get("raw/a.csv") == b"one"


def test_the_branch_reads_and_cannot_write(door):
    Visitor("naija-share", door("evening")).put("rates.parquet", b"one")
    branch = Visitor("naija-share", door("branch"))
    assert branch.get("rates.parquet") == b"one"
    with pytest.raises(SystemExit, match="branch may not"):
        branch.put("rates.parquet", b"two")
    with pytest.raises(SystemExit, match="branch may not"):
        Visitor("naija-second-copy", door("branch")).names()


def test_an_old_key_and_no_key(door, monkeypatch):
    with pytest.raises(SystemExit, match="that is over"):
        Visitor("naija-share", door("branch", until=time() - 1)).names()
    address = door("branch")
    monkeypatch.setenv("DEPOT_KEY", "branch.9999999999.0000")
    with pytest.raises(SystemExit, match="not one of ours"):
        Visitor("naija-share", address).names()
    monkeypatch.delenv("DEPOT_KEY")
    with pytest.raises(SystemExit, match="no key"):
        Visitor("naija-share", address).names()
