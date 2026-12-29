"""What can happen on an evening, done to the foreman. The steps are stand-ins here, so nothing has to be waited for."""

import csv
import sys
from datetime import date, datetime
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import cron
import days
import foreman
import town

LAB = Path(__file__).resolve().parents[1]
MONDAY, THURSDAY, FRIDAY = date(2027, 1, 25), date(2027, 1, 28), date(2027, 1, 29)


@pytest.fixture
def evening(tmp_path, monkeypatch):
    """Play one evening. Each step ends as the test has said, and 0 is what it says otherwise."""
    monkeypatch.chdir(tmp_path)
    (tmp_path / "plan.toml").write_text((LAB / "plan.toml").read_text(encoding="utf-8"), encoding="utf-8")
    begun = []

    def play(day=MONDAY, at="17:45", ends=None, dark=None):
        ends = {name: list(codes) for name, codes in (ends or {}).items()}

        def begin(step, evening):
            name = step["run"].split()[-1]
            begun.append((f"{town.now():%H:%M}", name))
            if name == dark:
                raise SystemExit(137)
            return (ends[name].pop(0) if ends.get(name) else 0), "words"

        monkeypatch.setattr(foreman, "begin", begin)
        town.set_to(datetime.fromisoformat(f"{day} {at}"))
        return foreman.do_evening(foreman.read_plan(), day)

    play.begun = begun
    play.names = lambda: [name for _, name in begun]
    return play


def test_nothing_is_begun_before_what_it_needs(evening):
    assert evening()
    order = evening.names()
    for name, step in foreman.read_plan().items():
        for other in step["after"]:
            assert name not in order or other not in order or order.index(other) < order.index(name)


def test_a_busy_machine_is_asked_again_after_longer_pauses(evening):
    assert evening(ends={"prices": [75, 75, 75, 0]})
    assert [clock for clock, name in evening.begun if name == "prices"] == ["17:45", "17:50", "18:00", "18:20"]


def test_after_five_times_it_is_no_longer_called_busy(evening):
    assert not evening(ends={"prices": [75] * 9})
    assert evening.names().count("prices") == 5
    assert "values" not in evening.names()


def test_what_is_not_there_is_looked_for_until_the_time_in_the_plan(evening):
    assert not evening(ends={"prices": [3] * 99})
    clocks = [clock for clock, name in evening.begun if name == "prices"]
    assert clocks[:3] == ["17:45", "18:00", "18:15"] and clocks[-1] == "21:00"


def test_the_foreman_does_other_work_while_it_waits(evening):
    evening(ends={"prices": [3, 0]})
    assert evening.names()[:3] == ["prices", "holdings", "prices"]


def test_what_is_no_good_is_not_tried_again(evening):
    assert not evening(ends={"check": [1]})
    assert evening.names().count("check") == 1


def test_only_what_hangs_on_it_is_stopped(evening):
    evening(ends={"report": [1]})
    assert "letters" in evening.names() and "close" not in evening.names()


def test_a_step_that_is_left_out_does_not_hold_up_the_others(evening):
    assert evening(MONDAY)
    assert "second_copy" not in evening.names() and "close" in evening.names()


def test_friday_has_one_step_more(evening):
    assert evening(FRIDAY)
    assert "second_copy" in evening.names()


def test_after_a_power_cut_only_what_is_open_is_done(evening):
    with pytest.raises(SystemExit):
        evening(dark="values")
    first = evening.names()
    assert evening(at="20:40")
    assert evening.names()[len(first):] == ["values", "letters", "report", "close"]


def test_nobody_gets_a_letter_about_a_past_evening(evening):
    assert evening(THURSDAY, at="22:01")
    assert "letters" not in evening.names() and "close" in evening.names()


def test_a_second_go_does_nothing(evening):
    evening()
    before = len(evening.begun)
    assert evening(at="20:00")
    assert len(evening.begun) == before


def test_a_second_go_says_what_has_stopped_and_since_when(evening, capsys):
    evening(FRIDAY, ends={"check": [1]})
    capsys.readouterr()
    assert not evening(FRIDAY, at="20:35")
    assert capsys.readouterr().out.startswith("  17:45  check        stopped   words")
    assert evening.names().count("check") == 1


def test_again_means_the_step_and_all_that_hangs_on_it(evening):
    evening(ends={"check": [1]})
    before = len(evening.begun)
    foreman.again(foreman.read_plan(), MONDAY, "prices")
    assert evening(at="20:35")
    assert evening.names()[before:] == ["prices", "check", "values", "letters", "report", "close"]


def test_the_open_evenings_are_found_the_oldest_first(evening):
    evening(MONDAY)
    evening(date(2027, 1, 26), ends={"check": [1]})
    town.set_to(datetime(2027, 1, 29, 17, 45))
    assert [f"{day:%A}" for day in foreman.open_evenings()] == ["Wednesday", "Thursday", "Friday"]
    town.set_to(datetime(2027, 1, 29, 17, 44))
    assert [f"{day:%A}" for day in foreman.open_evenings()] == ["Wednesday", "Thursday"]


@pytest.mark.parametrize(("change", "words"), [
    (('after = ["prices"]', 'after = ["letters"]'), "wait for each other"),
    (('after = ["prices"]', 'after = ["price"]'), "there is no such step"),
])
def test_a_plan_that_can_never_be_finished_is_refused(tmp_path, change, words):
    place = tmp_path / "plan.toml"
    place.write_text((LAB / "plan.toml").read_text(encoding="utf-8").replace(*change), encoding="utf-8")
    with pytest.raises(ValueError, match=words):
        foreman.read_plan(place)


def test_a_holiday_is_known_from_the_day_on_which_it_was_announced():
    added = date(2024, 4, 11)
    assert days.is_open(added, known_on=date(2024, 4, 8))
    assert not days.is_open(added, known_on=date(2024, 4, 9))


@pytest.mark.parametrize(("field", "value", "answer"), [
    ("*", 7, True), ("45", 45, True), ("45", 44, False), ("1-5", 5, True), ("1-5", 6, False), ("1,3,5", 3, True), ("1,3,5", 4, False)])
def test_the_five_fields_of_cron(field, value, answer):
    assert cron.fits(field, value) is answer


def test_the_diary_can_be_read_by_anybody(evening, tmp_path):
    evening()
    with open(tmp_path / "diary.csv", encoding="utf-8", newline="") as file:
        lines = list(csv.DictReader(file))
    assert lines[0]["what"] == "begun" and lines[-1] == lines[-1] | {"step": "close", "what": "done"}
