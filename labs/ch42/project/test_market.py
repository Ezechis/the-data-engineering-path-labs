"""The exchange's list goes by, and the totals stay. Everything here is made up in the test."""

import sys
from datetime import date
from decimal import Decimal
from itertools import count, islice
from pathlib import Path

import duckdb
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import land  # noqa: E402
import market  # noqa: E402

HEADING = "line_no,moment,what,symbol,quantity,price_ngn,country\n"
GOOD = {"line_no": "1", "moment": "2027-01-18 10:00:00.000", "what": "deal", "symbol": "CHIBANK", "quantity": "10", "price_ngn": "75.50"}


@pytest.fixture(autouse=True)
def own_folder(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)


def a_list(*lines: str, name: str = "list.csv") -> Path:
    path = Path(name)
    path.write_text(HEADING + "".join(f"{number:09d},2027-01-18 10:00:00.000,{line},NG\n" for number, line in enumerate(lines, 1)),
                    encoding="utf-8")
    return path


def test_only_deals_are_added_up():
    told = market.take(a_list("deal,CHIBANK,10,75.50", "placed,CHIBANK,900,75.00", "deal,CHIBANK,2,75.00", "deal,BETAOIL,1,89.00"))
    assert told == "2027-01-18: 3 deals in 2 shares, put aside: nothing, kept as raw/market_days/2027-01-18/1/totals.csv"
    text = Path("raw/market_days/2027-01-18/1/totals.csv").read_text(encoding="utf-8")
    assert text.splitlines()[1:] == ["2027-01-18,BETAOIL,1,1,89.00", "2027-01-18,CHIBANK,2,12,905.00"]


def test_the_same_list_twice_is_kept_once_and_a_corrected_one_beside_it():
    market.take(a_list("deal,CHIBANK,10,75.50"))
    assert "the same as raw/market_days/2027-01-18/1/" in market.take(a_list("deal,CHIBANK,10,75.50"))
    market.take(a_list("deal,CHIBANK,11,75.50"))
    assert land.newest("market_days") == {"2027-01-18": "raw/market_days/2027-01-18/2/totals.csv"}


def test_an_odd_line_is_named_and_too_many_leave_nothing_behind(capsys):
    assert "put aside: 000000002" in market.take(a_list("deal,CHIBANK,10,75.50", "placed,CHIBANK,4O0,75.00"))
    assert market.main(["take", str(a_list("deal,CHIBANK,10,75.50", *["deal,CHIBANK,,75.00"] * 11, name="bad.csv"))]) == 1
    assert "11 odd lines" in capsys.readouterr().err
    assert [line["source"] for line in land.register()] == ["market_days", "market_aside"]
    [_, line] = Path("raw/market_aside/2027-01-18/1/lines.csv").read_text(encoding="utf-8").splitlines()
    assert line.startswith('2027-01-18,000000002,"000000002,2027-01-18 10:00:00.000,placed,CHIBANK,4O0')


def test_a_better_list_leaves_nothing_aside():
    market.take(a_list("deal,CHIBANK,10,75.50", "deal,CHIBANK,4O0,75.00"))
    market.take(a_list("deal,CHIBANK,10,75.50", "deal,CHIBANK,400,75.00"))
    newest = Path(land.newest("market_aside")["2027-01-18"])
    assert newest.parent.name == "2" and newest.read_text(encoding="utf-8") == "day,line_no,line\n"


def test_two_days_in_one_list_are_refused():
    path = a_list("deal,CHIBANK,10,75.50")
    path.write_text(path.read_text(encoding="utf-8") + "2,2027-01-19 10:00:00.000,deal,CHIBANK,10,75.50,NG\n", encoding="utf-8")
    with pytest.raises(ValueError, match="about 2 days"):
        market.take(path)


def test_a_column_with_another_name_is_refused_with_the_name_of_whom_to_ring(capsys):
    path = a_list("deal,CHIBANK,10,75.50")
    path.write_text(path.read_text(encoding="utf-8").replace("price_ngn", "price"), encoding="utf-8")
    assert market.main(["take", str(path)]) == 1
    assert "REFUSED: list.csv has no column price_ngn. It was agreed with Mrs Ladipo" in capsys.readouterr().err
    assert not Path("raw").exists()


def test_it_takes_one_line_at_a_time():
    taken = []
    endless = (taken.append(number) or GOOD for number in count())
    assert len(list(islice(market.deals(endless, []), 3))) == 3 and taken == [0, 1, 2]


def test_our_part_counts_one_side_of_each_deal():
    Path("work").mkdir()
    with duckdb.connect(market.DATABASE) as database:
        database.execute("CREATE TABLE dim_security AS SELECT 1 AS security_key, 'CHIBANK' AS symbol")
        database.execute("CREATE TABLE fact_trades AS SELECT DATE '2027-01-18' AS day, 1 AS security_key, 151.00 AS naira")
    market.take(a_list("deal,CHIBANK,10,75.50"))
    assert list(market.ours()) == ["2027-01-18       0.0 million naira   ours   0.00   10.000%"]


def test_money_is_exact():
    [deal] = market.deals([GOOD], [])
    assert deal == market.Deal(date(2027, 1, 18), "CHIBANK", 10, Decimal("75.50"))
