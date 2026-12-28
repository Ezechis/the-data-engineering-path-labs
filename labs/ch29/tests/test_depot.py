"""Does the depot do what it promises, and does the stock book hold when several people write at once?"""

from pathlib import Path
from threading import Event, Thread

import depot
import pytest
from january import lay_down
from stock_book import Conflict, Table
from visitor import NameTaken, Visitor


@pytest.fixture
def address(tmp_path):
    """Open a depot of its own for each test, at any address that is free."""
    ours = depot.open_depot(tmp_path / "depot", port=0)
    Thread(target=ours.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{ours.server_port}"
    ours.shutdown()
    ours.server_close()


@pytest.fixture
def ada(address):
    return Visitor("naija", address)


def all_at_once(*jobs):
    """Do several things at the same time, and wait until all are done."""
    threads = [Thread(target=job) for job in jobs]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()


def test_a_thing_comes_back_as_it_was(ada):
    body = bytes(range(256)) * 9
    ada.put("raw/rates.json", body)
    assert ada.get("raw/rates.json") == body
    assert ada.get("raw/rates.json", "10-19") == body[10:20]
    assert ada.get("raw/rates.json", "-8") == body[-8:]
    assert ada.size["raw/rates.json"] == len(body)


def test_nothing_is_there_under_another_name(ada):
    ada.put("raw/rates.json", b"1")
    with pytest.raises(OSError, match="404"):
        ada.get("raw/")
    ada.delete("raw/rates.json")
    with pytest.raises(OSError, match="404"):
        ada.get("raw/rates.json")


def test_folders_are_only_cut_off_names(ada):
    for name in ("raw/a/1", "raw/b/1", "raw/readme", "share/1"):
        ada.put(name, b"x")
    assert ada.names(cut_at="/") == ["raw/", "share/"]
    assert ada.names("raw/", cut_at="/") == ["raw/a/", "raw/b/", "raw/readme"]
    assert ada.names("raw/a") == ["raw/a/1"]


def test_a_long_list_comes_in_several_parts(ada):
    names = [f"n/{number:05d}" for number in range(1005)]
    for name in names:
        ada.put(name, b"")
    ada.visits = 0
    assert ada.names("n/") == names
    assert ada.visits == 2


def test_only_one_of_many_gets_a_free_name(address):
    got = []

    def try_it(who):
        try:
            Visitor("naija", address).put("the/name", str(who).encode(), only_if_free=True)
            got.append(who)
        except NameTaken:
            pass

    all_at_once(*(lambda who=who: try_it(who) for who in range(12)))
    assert len(got) == 1
    assert Visitor("naija", address).get("the/name") == str(got[0]).encode()


def test_eight_people_change_a_table_and_nothing_is_lost(address):
    all_at_once(*(lambda who=who: Table(Visitor("naija", address), "t").change([f"file-{who}"], [], "one more") for who in range(8)))
    table = Table(Visitor("naija", address), "t")
    assert table.files() == [f"file-{who}" for who in range(8)]
    assert table.newest() == 8


def test_a_reader_never_sees_half_a_change(address):
    """Files are exchanged in pairs, again and again. A reader must always find exactly one pair."""
    writer, reader = (Table(Visitor("naija", address), "t") for _ in range(2))
    writer.change(["a0", "b0"], [], "the beginning")
    done, seen = Event(), set()

    def write():
        for number in range(1, 40):
            writer.change([f"a{number}", f"b{number}"], [f"a{number - 1}", f"b{number - 1}"], "exchanged")
        done.set()

    def read():
        while not done.is_set():
            seen.add(tuple(reader.files()))

    all_at_once(write, read)
    assert seen and all(len(pair) == 2 and pair[0][1:] == pair[1][1:] for pair in seen)


def test_an_old_page_still_says_what_it_said(ada):
    table = Table(ada, "t")
    table.change(["old"], [], "first")
    table.change(["new"], ["old"], "second")
    assert (table.files(1), table.files(2)) == (["old"], ["new"])


def test_what_somebody_else_has_replaced_cannot_be_replaced_again(ada):
    table = Table(ada, "t")
    table.change(["january"], [], "first")
    table.change(["january-together"], ["january"], "put together")
    with pytest.raises(Conflict):
        table.change(["january-corrected"], ["january"], "corrected")


def test_the_depot_forgets_nothing_when_it_closes(tmp_path):
    for body in (b"one", b"two"):
        ours = depot.open_depot(tmp_path, port=0)
        Thread(target=ours.serve_forever, daemon=True).start()
        ada = Visitor("naija", f"http://127.0.0.1:{ours.server_port}")
        if body == b"one":
            ada.put("a", body)
        assert ada.get("a") == b"one"
        ada.line.close()
        ours.shutdown()
        ours.server_close()


def test_the_lab_lays_the_same_trades_down(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    Path("work").mkdir()
    Path("work/trades.csv").write_text("trade_no,traded_on,symbol,quantity,price,client_no,remark\n1,2026-01-05,A,2,3.00,01,x\n2,2026-02-02,A,2,3.00,01,x\n")
    lay_down(Path("work/days"))
    assert sorted(file.name for file in Path("work/days").iterdir()) == ["2026-01-05.parquet", "2026-02.parquet", "2026-03.parquet"]
