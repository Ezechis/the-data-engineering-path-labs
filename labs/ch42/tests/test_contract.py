"""One agreement, and small deliveries and changes in which one thing is different."""

import copy

import duckdb
import pytest

import contract

AGREED = {
    "version": "1.4.0",
    "schema": [{"name": "list", "properties": [
        {"name": "day", "logicalType": "date", "required": True},
        {"name": "close", "logicalType": "number", "required": True},
        {"name": "note", "logicalType": "string"}],
        "quality": [{"metric": "rowCount", "mustBe": 2}]}],
    "slaProperties": [{"property": "timeOfAvailability", "value": "18:00+01:00"}],
}


def found(*rows, headings=("day", "close", "note")):
    """Hold a few rows against the agreement."""
    with duckdb.connect() as database:
        database.execute(f"CREATE TABLE came ({', '.join(f'{name} VARCHAR' for name in headings)})")
        database.executemany(f"INSERT INTO came VALUES ({', '.join('?' * len(headings))})", rows)
        return contract.hold_against(database, "came", AGREED)


GOOD = [("2027-02-22", "79.60", None), ("2027-02-23", "80.10", "late")]


def test_what_is_as_agreed_is_let_through():
    assert found(*GOOD) == []


@pytest.mark.parametrize(("rows", "words"), [
    ([GOOD[0], ("2027-02-23", None, None)], "DOUBTFUL  close is blank in 1 of the lines"),
    ([GOOD[0], ("2027-02-23", "eighty", None)], "BROKEN    close is no number in 1 of the lines"),
    ([GOOD[0]], "DOUBTFUL  rowCount is 1, and 2 was agreed"),
])
def test_what_is_not_as_agreed_is_named(rows, words):
    assert found(*rows) == [words]


def test_a_new_name_is_a_missing_column_and_a_new_one():
    lines = found(*GOOD, headings=("day", "closing_price", "note"))
    assert lines == ["BROKEN    close is missing", "new       closing_price. The contract does not have it"]


def changed(change):
    """Return the agreement after a change."""
    later = copy.deepcopy(AGREED)
    change(later["schema"][0]["properties"], later)
    return contract.compare(AGREED, later)[1]


@pytest.mark.parametrize(("change", "number"), [
    (lambda columns, all_of_it: columns.append({"name": "high", "logicalType": "number"}), "1.5.0"),
    (lambda columns, all_of_it: columns.pop(), "2.0.0"),
    (lambda columns, all_of_it: columns[1].update(name="closing_price"), "2.0.0"),
    (lambda columns, all_of_it: columns[1].update(required=False), "2.0.0"),
    (lambda columns, all_of_it: all_of_it["slaProperties"][0].update(value="19:00+01:00"), "2.0.0"),
    (lambda columns, all_of_it: all_of_it["slaProperties"][0].update(value="17:00+01:00"), "1.4.0"),
])
def test_the_number_follows_from_the_change(change, number):
    assert changed(change) == number
