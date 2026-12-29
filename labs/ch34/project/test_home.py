"""Data has a home, and an agreement at the door. This needs no data and no network."""

import json
import re
import sys
from datetime import date
from pathlib import Path

import pytest

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT / "src"))
import agree  # noqa: E402
import fetch_list  # noqa: E402
import land  # noqa: E402
import play  # noqa: E402

DAY = date(2026, 2, 2)
AGREEMENTS = sorted((PROJECT / "agreements").glob("*.json"))


@pytest.fixture(autouse=True)
def empty_folder(tmp_path, monkeypatch):
    """Do every test in an empty folder of its own."""
    monkeypatch.chdir(tmp_path)


def test_nothing_in_raw_is_ever_replaced():
    first, _ = land.keep(b"one", "trades", DAY, "trades.csv")
    second, _ = land.keep(b"two", "trades", DAY, "trades.csv")
    assert (Path(first).read_bytes(), Path(second).read_bytes()) == (b"one", b"two")
    assert land.newest("trades") == {"2026-02-02": second}


def test_a_file_that_was_touched_is_found():
    place, _ = land.keep(b"one", "trades", DAY, "trades.csv")
    assert land.faults() == []
    Path(place).chmod(0o644)
    Path(place).write_bytes(b"One")
    assert land.faults() == [f"CHANGED: {place}"]


def test_a_file_that_was_forgotten_in_the_old_folder_is_found():
    for name, body in (("one.csv", b"one"), ("two.csv", b"two")):
        Path("came").mkdir(exist_ok=True)
        Path("came", name).write_bytes(body)
    land.keep(b"one", "trades", DAY, "one.csv")
    assert land.without_a_copy(Path("came")) == (2, ["came/two.csv"])


def test_two_days_with_the_same_contents_are_two_deliveries():
    """On a public holiday the bank sends yesterday's list again. Both days must be kept, each as its own."""
    Path("came").mkdir()
    monday, tuesday = (Path("came", f"cbn_2026-12-{day}.json") for day in (21, 22))
    for file in (monday, tuesday):
        file.write_bytes(b"the same list")
    land.keep(b"the same list", "cbn_day", date(2026, 12, 21), monday.name)
    assert land.without_a_copy(Path("came")) == (2, [tuesday.as_posix()])
    land.keep(b"the same list", "cbn_day", date(2026, 12, 21), tuesday.name)
    assert land.without_a_copy(Path("came")) == (2, [tuesday.as_posix()]), "kept for the wrong day"
    land.keep(b"the same list", "cbn_day", date(2026, 12, 22), tuesday.name)
    assert land.without_a_copy(Path("came")) == (2, [])


def test_a_list_that_has_not_changed_is_not_kept_twice(monkeypatch, capsys):
    Path("agreements").mkdir()
    Path("agreements/rates.json").write_text('{"address": "https://example.com/rates"}', encoding="utf-8")
    place, _ = land.keep(b"the list", "rates", DAY, "list.json")
    monkeypatch.setattr(fetch_list, "fetch", lambda address, settings: b"the list")
    assert fetch_list.main("rates") == 0
    assert capsys.readouterr().out == f"the same as {place}\n" and len(land.register()) == 1


def test_a_client_number_without_its_zeros_stays_outside():
    Path("clients.csv").write_text("client_no,name,city,risk_profile\n4127,Adaeze Obi,Lagos,2\n", encoding="utf-8")
    assert agree.main(str(PROJECT / "agreements" / "clients.json"), "clients.csv", "clients.parquet") == 1
    assert not Path("clients.parquet").exists()


@pytest.mark.parametrize("path", AGREEMENTS, ids=lambda path: path.stem)
def test_every_agreement_says_what_a_line_is_and_who_agreed(path):
    agreement = json.loads(path.read_text(encoding="utf-8"))
    assert re.search(r"One (line|record) is one ", agreement["what"]) and agreement["agreed"] and agreement["columns"]


def test_the_database_needs_nothing_from_work_that_nobody_makes():
    asked = {name for path in (PROJECT / "sql").glob("*.sql")
             for name in re.findall(r"'work/([^']+)'", path.read_text(encoding="utf-8"))}
    assert asked <= {*(f"{name}.parquet" for name in (*play.LISTS, *(path.stem for path in AGREEMENTS))), "prices.csv", "refused.csv"}


def test_everything_that_has_an_agreement_goes_into_the_database():
    asked = re.search(r"^sources=\((.*?)\)", (PROJECT / "make_db.sh").read_text(encoding="utf-8"), re.M | re.S).group(1)
    assert {*asked.split(), *play.SOURCES} == {path.stem for path in AGREEMENTS}
