import dagster as dg
import evening
import pytest


@pytest.fixture
def begun(monkeypatch):
    """Nothing real is begun. Only write down what would have been."""
    commands = []
    monkeypatch.setattr(evening, "run", lambda *command: commands.append(" ".join(command)) or (0, "good"))
    return commands


def context(day="2027-01-25"):
    return dg.build_asset_context(partition_key=day)


def test_each_program_is_told_its_evening(begun):
    evening.database(context("2027-01-26"))
    evening.looked(context("2027-01-26"))
    evening.kept(context("2027-01-26"))
    assert begun == ["bash night.sh 2027-01-26", "python src/look.py 2027-01-26", "python src/lake.py keep 2027-01-26"]


def test_on_fridays_we_ask_for_everything_as_well(begun):
    evening.answers(context("2027-01-28"))
    assert begun == ["bash ask_office.sh"]
    evening.answers(context("2027-01-29"))
    assert begun[1:] == ["bash ask_office.sh", "python src/take_in.py everything"]


def test_a_list_without_its_marker_is_not_taken(begun, monkeypatch, tmp_path):
    monkeypatch.setattr(evening, "LISTS", tmp_path)
    (tmp_path / "2027-01-25.csv").write_text("half a list")
    with pytest.raises(dg.RetryRequested):
        evening.market(context())
    assert begun == []
    (tmp_path / "2027-01-25.csv.done").touch()
    evening.market(context())
    assert len(begun) == 1


def test_what_is_refused_stops_and_is_not_tried_again(monkeypatch):
    monkeypatch.setattr(evening, "run", lambda *command: (1, "a line\nREFUSED: this cannot be"))
    with pytest.raises(dg.Failure) as problem:
        evening.database(context())
    assert problem.value.description == "exit code 1: REFUSED: this cannot be"
    assert problem.value.allow_retries is False


@pytest.mark.parametrize(("clock", "expected"), [
    ("2027-01-25 16:59:00", []),
    ("2027-01-25 17:00:00", ["2027-01-25"]),
    ("2027-01-28 09:00:00", ["2027-01-25", "2027-01-26", "2027-01-27"]),
])
def test_every_evening_that_is_over_is_asked_for(monkeypatch, clock, expected):
    monkeypatch.setattr(evening, "run", lambda *command: (0, clock))
    asked = evening.the_office_has_closed(dg.build_sensor_context())
    assert [run.run_key for run in asked] == expected if expected else isinstance(asked, dg.SkipReason)


def test_there_is_no_evening_on_a_holiday():
    days = evening.EVENINGS.get_partition_keys()
    assert "2027-03-25" in days and "2027-03-26" not in days
    assert "2027-01-30" not in days


def test_nobody_uses_an_evening_before_it_was_looked_at():
    assert evening.looked.asset_deps[dg.AssetKey("looked")] == {dg.AssetKey("database"), dg.AssetKey("market")}
    assert evening.kept.asset_deps[dg.AssetKey("kept")] == {dg.AssetKey("looked")}
    assert evening.our_part.asset_deps[dg.AssetKey("our_part")] == {dg.AssetKey("looked")}
