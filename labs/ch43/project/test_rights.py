"""What each card may do has to be what we meant. The gate asks this of every change in rights/."""

from pathlib import Path

import pytest
import rights

THING = "arn:aws:s3:::naija-share/rates.parquet"


def line(effect: str, action: str = "s3:GetObject", thing: str = "arn:aws:s3:::naija-share/*") -> rights.Line:
    return rights.Line(effect, effect, [action], [thing])


def test_every_card_may_do_what_we_meant_and_nothing_else():
    assert rights.different(Path("rights")) == []


@pytest.mark.parametrize(("lines", "answer"), [
    ([], False),
    ([line("Allow")], True),
    ([line("Allow", "s3:PutObject")], False),
    ([line("Allow", thing="arn:aws:s3:::naija-second-copy/*")], False),
    ([line("Allow", "*", "*"), line("Deny")], False),
])
def test_a_no_beats_every_yes_and_silence_is_a_no(lines, answer):
    assert rights.decide(lines, "s3:GetObject", THING)[0] is answer


def test_no_card_may_do_everything():
    held = rights.cards(Path("rights"))
    assert not [one.name for lines in held.values() for one in lines if one.effect == "Allow" and "*" in "".join(one.actions)]
