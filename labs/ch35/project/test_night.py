"""One night's work, twice, out of order and all at once. This needs no data: a small brokerage is made here."""

import shutil
import sys
from datetime import date
from pathlib import Path

import duckdb
import pytest

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT / "src"))
import land  # noqa: E402
import materialize  # noqa: E402
import night  # noqa: E402
import same  # noqa: E402

HEADING = "trade_id,trade_date,client_no,symbol,side,quantity,price_ngn,branch_code,changed_at"
SCHEMA = ("clients", "trades", "branches", "holdings", "answers_in")
PEOPLE = """
    INSERT INTO clients VALUES ('0004127', 'Adaeze Obi', 'Abuja', 2), ('0013350', 'Kola Bello', 'Ibadan', 1);
    INSERT INTO securities VALUES ('BETAOIL', 'Beta Oil', 'Energy'), ('CHIBANK', 'Chi Bank', 'Banks');
    INSERT INTO branches VALUES ('LAG', 'Lagos'), ('ABJ', 'Abuja');
    INSERT INTO trades VALUES ('T-2000', '2026-12-23', '0004127', 'BETAOIL', 'BUY', 100, 90);
    INSERT INTO opening_holdings VALUES ('0004127', 'BETAOIL', 100);
    INSERT INTO month_ends VALUES ('2026-12-31', 'BETAOIL', 90), ('2026-12-31', 'CHIBANK', 70);
    CREATE TABLE client_history AS
    SELECT client_no, name, city, risk_profile, DATE '2020-01-01' AS valid_from, DATE '9999-12-31' AS valid_until FROM clients"""


def trade(number: int, day: int, quantity: int = 100, branch: str = "LAG", client: str = "0004127", month: str = "2027-01") -> str:
    return f"T-{number},{month}-{day:02},{client},BETAOIL,BUY,{quantity},90.00,{branch},2027-01-{day:02} 10:00:00"


OLD = trade(2000, 23, branch="", month="2026-12")          # it is there before the first night
MONDAY = [OLD, trade(2001, 4), trade(2002, 4, branch="")]
ANSWERS = [                                             # the evening, the name, and the lines
    (4, "everything", MONDAY),
    (5, "after_1", [trade(2002, 4, 10, branch="ABJ"), trade(2003, 5)]),
    (5, "numbers", ["T-2000", "T-2001", "T-2002", "T-2003"]),
    (6, "after_2", [trade(2004, 30, month="2026-12"), trade(2005, 6)]),
    (6, "numbers", ["T-2000", "T-2002", "T-2003", "T-2004", "T-2005"])]


@pytest.fixture(scope="module")
def made_once(tmp_path_factory):
    """Make a small brokerage with all the answers in raw/. That takes a while, so it is done once for all tests."""
    folder = tmp_path_factory.mktemp("made") / "brokerage"
    folder.mkdir()
    with pytest.MonkeyPatch.context() as patch:
        patch.chdir(folder)
        for name in ("agreements", "star"):
            shutil.copytree(PROJECT / name, name)
        Path("work").mkdir()
        Path("docs").mkdir()
        with duckdb.connect("night.duckdb") as database:
            for name in SCHEMA:
                database.execute((PROJECT / "sql" / f"{name}.sql").read_text(encoding="utf-8"))
            database.execute(PEOPLE)
        assert materialize.main("--in", "night.duckdb") == 0
        for day, name, lines in ANSWERS:
            source, heading = ("office_numbers", "trade_id") if name == "numbers" else ("office_trades", HEADING)
            land.keep(("\n".join([heading, *lines]) + "\n").encode(), source, date(2027, 1, day), f"{name}.csv")
    return folder


@pytest.fixture
def brokerage(made_once, tmp_path, monkeypatch):
    """Give each test a copy of its own, and return its database."""
    shutil.copytree(made_once, tmp_path / "brokerage")
    monkeypatch.chdir(tmp_path / "brokerage")
    return "night.duckdb"


def nights(place: str, *days: int) -> None:
    for day in days:
        assert night.main([f"2027-01-{day:02}", "--in", place]) == 0


def test_the_same_night_twice_changes_nothing(brokerage, capsys):
    nights(brokerage, 4, 5)
    shutil.copy(brokerage, "once.duckdb")
    capsys.readouterr()
    nights(brokerage, 5, 5, 4)
    assert "0 answers" in capsys.readouterr().out
    assert not any(same.differences("once.duckdb", brokerage).values())


def test_night_by_night_is_the_same_as_all_at_once(brokerage):
    shutil.copy(brokerage, "at_once.duckdb")
    nights(brokerage, 4, 5, 6)
    nights("at_once.duckdb", 6)
    assert not any(same.differences("at_once.duckdb", brokerage).values())


def test_the_short_way_is_the_same_as_the_long_way(brokerage):
    nights(brokerage, 4, 6)
    shutil.copy(brokerage, "long.duckdb")
    assert materialize.main("--in", "long.duckdb") == 0
    assert not any(same.differences("long.duckdb", brokerage).values())


def test_a_trade_that_comes_late_changes_its_own_day_and_the_holdings(brokerage, capsys):
    nights(brokerage, 4, 5)
    with duckdb.connect(brokerage) as database:
        before = database.execute("SELECT sum(quantity) FROM fact_holdings").fetchone()[0]
    capsys.readouterr()
    nights(brokerage, 6)
    assert "made again: 2026-12-30 2027-01-04 2027-01-06" in capsys.readouterr().out, "T-2001 was a trade of the 4th"
    with duckdb.connect(brokerage) as database:
        assert database.execute("SELECT sum(quantity) FROM fact_holdings").fetchone()[0] == before + 100


@pytest.mark.parametrize(("line", "why"), [
    (trade(2005, 6, client="0013350"), "T-2005 has another client"),
    (trade(2006, 7, client="0099999"), "0099999"),
    (trade(2006, 7).replace("BUY", "GIFT"), "is not as agreed")])
def test_a_night_that_cannot_be_right_says_so(brokerage, capsys, line, why):
    land.keep(f"{HEADING}\n{line}\n".encode(), "office_trades", date(2027, 1, 7), "after_3.csv")
    assert night.main(["2027-01-07", "--in", brokerage]) == 1
    assert why in capsys.readouterr().err


def test_an_answer_that_was_set_aside_is_passed_over(brokerage):
    place, _ = land.keep(b"trade_id\nT-2005\n", "office_numbers", date(2027, 1, 7), "numbers.csv")
    Path("docs/set-aside.txt").write_text(f"{place}  half a list\n", encoding="utf-8")
    nights(brokerage, 7)
    with duckdb.connect(brokerage) as database:
        assert database.execute("SELECT count(*) FROM trades").fetchone()[0] == 5
