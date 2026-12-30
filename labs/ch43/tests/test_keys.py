"""A key is good for an hour, for one card, and only with its own seal."""

from datetime import datetime

import pytest

import keys
from rights import Line

SIX = datetime(2027, 3, 30, 18)


@pytest.fixture
def key(monkeypatch):
    """Lend the evening's card to ada, whatever is in rights/ at the moment."""
    monkeypatch.setattr(keys, "cards", lambda: {"ada": one_line("sts:AssumeRole", "*"), "evening": one_line("s3:GetObject", "*"), "reader": []})
    return keys.lend("evening", SIX, "ada")


def one_line(action, thing):
    return [Line("a.json", "One", "Allow", (action,), (thing,), {})]


def test_it_opens_what_the_card_opens_and_nothing_else(key):
    assert keys.ask(key, SIX, "read a list").startswith("YES")
    assert keys.ask(key, SIX, "rent a computer").startswith("NO")


def test_after_an_hour_it_is_worth_nothing(key):
    assert keys.ask(key, datetime(2027, 3, 30, 18, 59), "read a list").startswith("YES")
    assert keys.ask(key, datetime(2027, 3, 30, 19), "read a list") == "NO: the key was good until 2027-03-30 19:00"


def test_whoever_changes_the_text_breaks_the_seal(key):
    longer = f"{keys.wrap(keys.read(key) | {'until': '2027-12-31 23:59'})}.{key.split('.')[1]}"
    assert keys.ask(longer, SIX, "read a list") == "NO: this seal does not belong to this text"


def test_not_everybody_may_borrow(key):
    with pytest.raises(SystemExit, match="reader may not borrow"):
        keys.lend("evening", SIX, "reader")
