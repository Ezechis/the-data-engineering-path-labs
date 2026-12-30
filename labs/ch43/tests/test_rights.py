"""Small rights, whose answers one can see at a glance."""

import pytest

from rights import Line, decide, fits

THING = "arn:aws:s3:::naija-raw/clients.csv"


def line(effect="Allow", actions=("s3:GetObject",), things=("arn:aws:s3:::naija-raw/*",), condition=None):
    return Line("a.json", "One", effect, actions, things, condition or {})


def may(*lines, action="s3:GetObject", thing=THING, place="inside"):
    return decide(list(lines), action, thing, place)[0]


def test_where_nobody_has_said_anything_the_answer_is_no():
    assert not may()
    assert not may(line(), action="s3:PutObject")


def test_a_no_beats_every_yes_and_the_order_does_not_matter():
    wide, never = line(actions=("*",), things=("*",)), line("Deny")
    assert may(wide) and not may(wide, never) and not may(never, wide)


@pytest.mark.parametrize(("pattern", "value", "right"), [
    ("s3:*", "s3:GetObject", True),
    ("s3:Get*", "s3:PutObject", False),
    ("naija-raw/202?.csv", "naija-raw/2027.csv", True),
    ("naija-raw/*", "naija-raw-old/2027.csv", False),
    ("a.b", "axb", False),
])
def test_a_star_is_anything_and_a_question_mark_is_one(pattern, value, right):
    assert fits(pattern, value) is right


def test_large_and_small_letters_count_in_a_name_and_not_in_an_action():
    assert may(line(actions=("S3:getobject",)))
    assert not may(line(things=(THING,)), thing=THING.replace("clients", "Clients"))


def test_a_line_with_a_condition_counts_only_if_it_holds():
    doorstep = line("Deny", condition={"StringNotEquals": {"aws:SourceVpce": "vpce-0naija"}})
    assert may(line(), doorstep, place="inside") and not may(line(), doorstep, place="laptop")
