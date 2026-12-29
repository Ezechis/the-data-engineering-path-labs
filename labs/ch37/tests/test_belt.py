"""One line at a time: the answers, the memory, the doors and the loads."""

import subprocess
import sys
from datetime import date
from decimal import Decimal
from itertools import count, islice
from pathlib import Path

import duckdb
import pytest

import belt
import deals as writer
import doors
import exchange
import fill
import matrix

LAB = Path(__file__).resolve().parents[1]
GOOD = {"line_no": "1", "moment": "2026-01-12 10:00:00.000", "what": "deal", "symbol": "CHIBANK", "quantity": "10",
        "price_ngn": "62.50", "country": "NG"}


@pytest.fixture(autouse=True)
def own_folder(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(exchange, "A_DAY", 5000)


def run(*words):
    return subprocess.run([sys.executable, *map(str, words)], capture_output=True, text=True, encoding="utf-8")


def test_the_belt_and_the_database_say_the_same():
    exchange.write(date(2026, 1, 12), 3, "orders.csv")
    by_hand = belt.add_up(belt.only_deals(belt.checked(belt.rows("orders.csv"), [])))
    asked = duckdb.execute("""
        SELECT moment[:10], symbol, count(*), sum(quantity::BIGINT), sum(quantity::BIGINT * price_ngn::DECIMAL(18,2))
        FROM read_csv('orders.csv', all_varchar = true) WHERE what = 'deal' GROUP BY ALL""").fetchall()
    assert by_hand == {(day, symbol): tuple(rest) for day, symbol, *rest in asked}


def test_nothing_is_taken_before_somebody_asks():
    taken = []
    lines = (taken.append(number) or GOOD for number in count())
    chain = belt.only_deals(belt.checked(lines, []))
    assert taken == []
    assert len(list(islice(chain, 3))) == 3 and taken == [0, 1, 2]


@pytest.mark.parametrize("slip", [{"quantity": ""}, {"quantity": "-854"}, {"quantity": "0"}, {"price_ngn": "61,15"}])
def test_an_odd_line_is_put_aside_and_the_next_one_goes_on(slip):
    odd = []
    events = list(belt.checked([GOOD | slip | {"line_no": "7"}, GOOD], odd))
    assert odd == ["7"] and [event.line_no for event in events] == ["1"]


def test_a_chain_can_be_gone_through_once():
    chain = belt.only_deals(belt.checked([GOOD] * 4, []))
    assert sum(1 for _ in chain) == 4 and sum(1 for _ in chain) == 0


def test_a_broken_file_never_gets_its_name():
    with pytest.raises(ZeroDivisionError), doors.whole_file("list.csv") as file:
        file.write("one line\n")
        raise ZeroDivisionError
    assert list(Path().iterdir()) == []


def test_the_old_file_stays_until_the_new_one_is_whole():
    Path("list.csv").write_text("old", encoding="utf-8")
    with doors.whole_file("list.csv") as file:
        file.write("new")
        assert Path("list.csv").read_text(encoding="utf-8") == "old"
    assert Path("list.csv").read_text(encoding="utf-8") == "new" and len(list(Path().iterdir())) == 1


def test_too_many_odd_lines_and_there_is_no_file(monkeypatch):
    monkeypatch.setattr(writer, "rows", lambda path: [GOOD | {"quantity": "?"}] * 11 + [GOOD])
    with pytest.raises(ValueError, match="odd lines so far: 11"):
        writer.main("orders.csv", "deals.csv")
    assert not Path("deals.csv").exists()


def test_every_way_of_loading_brings_the_same_rows():
    lines = "2026-01-12,CHIBANK,5,62.50,NA\n" * 1201
    Path("deals.csv").write_text("day,symbol,quantity,price_ngn,country\n" + lines, encoding="utf-8")
    trips = {}
    for way in ("each", "together", "loads", "file"):
        with duckdb.connect() as database:
            database.execute(fill.TABLE)
            trips[way] = fill.fill(database, way, None)
            assert database.execute("SELECT count(*), sum(quantity), max(country) FROM deals").fetchone() == (1201, 6005, "NA")
    assert trips == {"each": 1201, "together": 1201, "loads": 3, "file": 1}


def test_twice_the_file_fits_into_the_same_room():
    needed = []
    for days in (20, 40):
        exchange.write(date(2026, 1, 12), days, "orders.csv")
        said = run(LAB / "room.py", 25, LAB / "belt.py", "orders.csv")
        assert said.returncode == 0, said.stderr
        needed.append(said.stdout.splitlines()[-1])
    assert needed[0] == needed[1] == "(it never held 25 MB)"


def test_the_matrix_wants_a_reason_and_adds_up():
    lines = [{"a": "2", "b": "1"}, {"a": "0", "b": "3"}]
    assert matrix.add_up(lines, ["a", "b"], [3, 1]) == {"a": 6, "b": 6}
    assert matrix.winner({"a": 6, "b": 6}) == "a and b"


def test_a_price_is_never_a_float():
    [event] = belt.checked([GOOD], [])
    assert event.price_ngn == Decimal("62.50") and event.quantity * event.price_ngn == Decimal("625.00")
