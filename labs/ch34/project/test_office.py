"""We ask the office, and put its answers together. This needs no office: a small one is made here."""

import sys
from datetime import date
from pathlib import Path

import duckdb
import pytest

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT / "src"))
import land  # noqa: E402
import play  # noqa: E402
import take_in  # noqa: E402

HEADING = "trade_id,trade_date,client_no,symbol,side,quantity,price_ngn,branch_code,changed_at"
MANY = [f"T-20{n:02}" for n in range(12)]


def trade(number: str, quantity: int = 100, branch: str = "", stamp: str = "2027-01-04 10:00:00") -> str:
    """Return one line of an answer."""
    return f"{number},2027-01-04,0004127,BETAOIL,BUY,{quantity},90.00,{branch},{stamp}"


@pytest.fixture
def answer(tmp_path, monkeypatch):
    """Return a function that keeps one answer, in an empty folder with the two agreements."""
    monkeypatch.chdir(tmp_path)
    for folder in ("work", "agreements"):
        Path(folder).mkdir()
    for source in play.SOURCES:
        Path(f"agreements/{source}.json").write_bytes((PROJECT / "agreements" / f"{source}.json").read_bytes())

    def keep(name: str, *lines: str) -> None:
        source, heading = ("office_numbers", "trade_id") if name == "numbers" else ("office_trades", HEADING)
        land.keep(("\n".join([heading, *lines]) + "\n").encode(), source, date(2027, 1, 4), f"{name}.csv")
    return keep


def trades() -> list[tuple]:
    """Return number and quantity of every trade that was put together."""
    return duckdb.sql("SELECT trade_id, quantity FROM 'work/trades.parquet' ORDER BY 1").fetchall()


def test_the_later_answer_counts_and_a_row_that_comes_twice_is_there_once(answer):
    answer("everything", trade("T-2001"), trade("T-2002"))
    answer("after_a", trade("T-2002"), trade("T-2001", 10), trade("T-2003"))
    assert play.main() == 0
    assert trades() == [("T-2001", 10), ("T-2002", 100), ("T-2003", 100)]


def test_only_an_answer_that_names_every_trade_takes_one_out(answer):
    answer("everything", trade("T-2001"), trade("T-2002"))
    answer("after_a", trade("T-2003"))
    assert play.main() == 0 and len(trades()) == 3
    answer("numbers", "T-2001", "T-2003")
    assert play.main() == 0 and [number for number, _ in trades()] == ["T-2001", "T-2003"]


def test_a_trade_from_the_app_has_no_branch(answer):
    answer("everything", trade("T-2001", branch="LAG"), trade("T-2002"))
    assert play.main() == 0
    assert duckdb.sql("FROM 'work/trade_branch.parquet'").fetchall() == [("T-2001", "LAG")]


@pytest.mark.parametrize(("name", "lines", "why"), [
    ("numbers", [*MANY, "T-2099"], "the office has T-2099, and no answer has brought them"),
    ("numbers", MANY[:1], "would take out 11 trades"),
    ("after_a", [trade("T-2001", 0).replace("BUY", "GIFT")], "is not as agreed")])
def test_an_answer_that_cannot_be_right_changes_nothing(answer, capsys, name, lines, why):
    answer("everything", *(trade(number) for number in MANY))
    assert play.main() == 0
    answer(name, *lines)
    assert play.main() == 1 and why in capsys.readouterr().err
    assert len(trades()) == 12


def test_nothing_at_all_is_not_an_office_without_trades(answer, capsys):
    assert play.main() == 1 and "there is no answer from the office" in capsys.readouterr().err


def test_an_answer_that_was_set_aside_is_kept_and_not_used(answer):
    answer("everything", *(trade(number) for number in MANY))
    answer("numbers", *MANY[:1])
    Path("docs").mkdir()
    play.SET_ASIDE.write_text("raw/office_numbers/2027-01-04/1/numbers.csv  half a list\n", encoding="utf-8")
    assert play.main() == 0 and len(trades()) == 12
    assert Path("raw/office_numbers/2027-01-04/1/numbers.csv").exists()


def test_we_ask_from_the_newest_stamp_and_a_little_before(answer, monkeypatch):
    with duckdb.connect("office.duckdb") as office:
        office.execute("CREATE TABLE clock AS SELECT TIMESTAMP '2027-01-04 17:00:00' AS now")
        office.execute("CREATE TABLE trades AS SELECT unnest(['T-2001', 'T-2002', 'T-2003']) AS trade_id, "
                       "unnest(['2027-01-04 09:00', '2027-01-04 16:58', '2027-01-04 16:59'])::TIMESTAMP AS changed_at")
    monkeypatch.setattr(take_in, "OFFICE", "office.duckdb")
    assert take_in.main(["new"]) == 1, "there is nothing yet to begin from"
    answer("everything", trade("T-2002", stamp="2027-01-04 16:59:00"))
    for words, rows in ((["new"], 0), (["new", "--back", "120"], 2)):
        assert take_in.main(words) == 0
        with open(land.register()[-1]["file"], encoding="utf-8") as kept:
            assert len(kept.readlines()) - 1 == rows
