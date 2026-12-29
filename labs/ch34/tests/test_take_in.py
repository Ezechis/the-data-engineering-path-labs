"""The week again, evening by evening, each time in a folder of its own."""

from datetime import date, datetime
from pathlib import Path

import collect
import compare
import duckdb
import land
import office
import play
import pytest
import take_in

LATE, SAME_SECOND, TAKEN_OUT, BEHIND_ITS_BACK = "T-1318", "T-1329", ["T-1307", "T-1313"], "T-1324"


@pytest.fixture(autouse=True)
def own_folder(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)


def week(*questions: list[str], evenings=(5, 6, 7, 8)) -> None:
    """Take in everything on Monday, and ask these questions on the other evenings."""
    for day in (4, *evenings):
        office.until(datetime(2027, 1, day, 17))
        for words in [["everything"]] if day == 4 else questions:
            assert take_in.main(words) == 0


def make_trades(file: str = "trades.duckdb") -> None:
    with duckdb.connect(file) as trades:
        play.play(trades)


def differences() -> tuple[list[str], ...]:
    """Return what only they have, what only we have, and what is not the same."""
    make_trades()
    with duckdb.connect() as both:
        both.execute("ATTACH 'trades.duckdb' AS ours; ATTACH 'office.duckdb' AS theirs (READ_ONLY)")
        return tuple(compare.compare(both).values())


def test_a_question_that_begins_at_the_mark_misses_the_late_one_and_the_one_in_the_same_second():
    week(["new"])
    assert differences() == ([LATE, SAME_SECOND], TAKEN_OUT, [BEHIND_ITS_BACK])


def test_looking_back_and_asking_for_the_numbers_leaves_only_what_has_no_stamp():
    week(["new", "--back", "120"], ["numbers"])
    assert differences() == ([], [], [BEHIND_ITS_BACK])


def test_asking_for_everything_finds_the_rest():
    week(["new", "--back", "120"], ["numbers"])
    take_in.main(["everything"])
    assert differences() == ([], [], [])


def test_an_evening_at_home_loses_nothing():
    week(["new", "--back", "120"], ["numbers"], evenings=(7, 8))
    assert differences() == ([], [], [])        # T-1324 came for the first time on Thursday, after its change


def test_without_a_first_time_there_is_nothing_to_begin_from(capsys):
    office.until(datetime(2027, 1, 4, 17))
    assert take_in.main(["new"]) == 1
    assert not Path("raw").exists()


def test_the_table_can_be_made_again_when_the_office_is_closed():
    week(["new", "--back", "120"], ["numbers"])
    make_trades("before.duckdb")
    Path("office.duckdb").unlink()
    make_trades()
    assert compare.main("trades.duckdb", "before.duckdb") == 0


def test_the_numbers_also_tell_what_never_came(capsys):
    week(["new"], ["numbers"])
    assert play.main() == 1
    assert f"the office has {LATE}, {SAME_SECOND}, and no answer has brought them" in capsys.readouterr().err


def test_half_a_list_of_numbers_takes_nothing_out(capsys):
    week(["new", "--back", "120"], ["numbers"])
    assert play.main() == 0
    whole = Path(play.DATABASE).read_bytes()
    land.keep(b"trade_id\nT-1001\nT-1002\n", "office_numbers", date(2027, 1, 8), "numbers.csv")
    assert play.main() == 1
    assert "would take out 340 trades" in capsys.readouterr().err
    assert Path(play.DATABASE).read_bytes() == whole


def test_an_answer_that_is_set_aside_stays_and_is_passed_over():
    week(["new", "--back", "120"], ["numbers"])
    line = land.keep(b"trade_id\nT-1001\n", "office_numbers", date(2027, 1, 8), "numbers.csv")
    bad = Path("raw/office_numbers/2027-01-08/2/numbers.csv")
    play.SET_ASIDE.write_text(f"{bad.as_posix()}  half a list\n", encoding="utf-8")
    assert line and bad.exists()
    assert differences() == ([], [], [BEHIND_ITS_BACK])


def test_no_answer_at_all_makes_no_table(capsys):
    assert play.main() == 1
    assert "there is no answer from the office" in capsys.readouterr().err


@pytest.mark.parametrize(("done", "expected"), [
    (None, "not finished yet"), ("2\n", "complete"), ("3\n", "REFUSED, 3 lines were promised, and here are 2")])
def test_a_file_stays_in_the_inbox_until_it_is_complete(tmp_path, done, expected):
    file = tmp_path / "trades_2027-01-06.csv"
    file.write_text("slip_no\nS-1\nS-2\n", encoding="utf-8")
    if done:
        file.with_name(file.name + ".done").write_text(done, encoding="utf-8")
    assert collect.state(file) == expected
