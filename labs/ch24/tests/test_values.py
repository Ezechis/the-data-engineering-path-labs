"""What can be read is read exactly. Everything else is refused, and the reason is given."""

import csv
import unicodedata
from datetime import UTC, date, datetime
from decimal import Decimal
from pathlib import Path

import pytest

from amounts import read_amount
from moments import moment
from read_prices import HEADINGS, read_line, read_list

LAB = Path(__file__).resolve().parents[1]


@pytest.mark.parametrize("written, amount", [
    ("₦1,548.20", "1548.20"), ("1234", "1234"), ("1,234", "1234"), ("(0.15)", "-0.15"), ("\u22120.40", "-0.40"), (" 7.50 ", "7.50")])
def test_an_amount_is_read_exactly(written, amount):
    assert read_amount(written) == Decimal(amount)


@pytest.mark.parametrize("dash", ["-", "\u2013", "\u2014", ""])
def test_a_dash_is_no_value_and_not_a_zero(dash):
    assert read_amount(dash) is None


@pytest.mark.parametrize("written", ["1.548,20", "1,23,000", "7.5O", "n.a.", "5₦3", "1,234,", "--5", "NaN"])
def test_what_does_not_fit_is_refused(written):
    with pytest.raises(ValueError):
        read_amount(written)


def test_the_same_figures_mean_something_else_with_another_mark():
    assert (read_amount("1,234", "."), read_amount("1,234", ",")) == (Decimal(1234), Decimal("1.234"))


def test_a_time_on_the_wall_becomes_a_moment():
    assert moment("2026-07-01 01:30", "Europe/London") == datetime(2026, 7, 1, 0, 30, tzinfo=UTC)
    assert moment("2026-10-25 01:30", "Africa/Lagos") == datetime(2026, 10, 25, 0, 30, tzinfo=UTC)


@pytest.mark.parametrize("written, why", [("2026-10-25 01:30", "twice"), ("2026-03-29 01:30", "never")])
def test_a_time_that_was_there_twice_or_never_is_refused(written, why):
    with pytest.raises(ValueError, match=why):
        moment(written, "Europe/London")


def test_a_share_that_was_not_traded_has_no_price_and_no_volume():
    assert read_line(["BETAOIL", "98.10", "-", "-", "-", "-"]) == (Decimal("98.10"), None, None, 0, 0)


@pytest.mark.parametrize("cells, why", [
    (["A", "18.40", "16.85", "1.36", "54,000", "1,007.10"], "is not 1.36 per cent"),
    (["A", "18.40", "-", "1.36", "54,000", "1,007.10"], "a dash beside a figure"),
    (["A", "-", "-", "-", "-", "-"], "no previous price"),
    (["A", "18.40"], "2 cells"),
    ([], "0 cells")])
def test_a_line_that_makes_no_sense_is_refused(cells, why):
    with pytest.raises(ValueError, match=why):
        read_line(cells)


@pytest.mark.parametrize("day, good, bad", [("2026-03-13", 8, 4), ("2026-03-16", 12, 0), ("2026-03-17", 11, 0)])
def test_accepted_and_refused_are_all_the_lines(day, good, bad):
    path = LAB / "data" / f"price_list_{day}.csv"
    accepted, refused = read_list(path)
    assert (len(accepted), len(refused)) == (good, bad)
    assert good + bad == len(path.read_text(encoding="utf-8").splitlines()) - 2


def test_the_value_is_in_naira_and_the_day_is_a_date():
    accepted, _ = read_list(LAB / "data" / "price_list_2026-03-16.csv")
    assert accepted[0][0] == date(2026, 3, 16)
    assert accepted[0][-1] == Decimal("74334960.00")


@pytest.mark.parametrize("name, title, headings, why", [
    ("2026-03-16", "17/03/2026", HEADINGS, "the title says 2026-03-17"),
    ("2026-03-16", "03/16/2026", HEADINGS, "does not match"),
    ("2026-03-16", "16/03/2026", [*HEADINGS[:-1], "Value (₦)"], "the headings are")])
def test_a_list_that_is_not_what_we_know_is_refused_as_a_whole(tmp_path, name, title, headings, why):
    path = tmp_path / f"{name}.csv"
    with open(path, "w", encoding="utf-8", newline="") as file:
        csv.writer(file).writerows([["Daily Price List", title], headings, ["A", "1.00", "-", "-", "-", "-"]])
    with pytest.raises(ValueError, match=why):
        read_list(path)


def test_two_of_the_names_differ_only_in_how_they_are_written_down():
    with open(LAB / "data" / "names.csv", encoding="utf-8", newline="") as file:
        names = {row["came_from"]: row["name"] for row in csv.DictReader(file)}
    assert names["web form"] != names["phone"]
    assert unicodedata.normalize("NFC", names["phone"]) == names["web form"]
