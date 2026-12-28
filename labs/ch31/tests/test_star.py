"""Does the star say the same as the firm's own tables, and does the program refuse a table that is not as it should be?"""

import re
import shutil
from pathlib import Path

import duckdb
import materialize
import pytest
from yours import fault

LAB = Path(__file__).parent.parent
NAMES = [line for line in (LAB / "star/order.txt").read_text(encoding="utf-8").splitlines() if not line.startswith("#")]


@pytest.fixture(scope="module")
def made(tmp_path_factory):
    """Make one database, with the firm's own tables and the star in it."""
    with pytest.MonkeyPatch.context() as patch:
        patch.chdir(LAB)
        patch.setattr(materialize, "DATABASE", str(tmp_path_factory.mktemp("made") / "year.duckdb"))
        with duckdb.connect(materialize.DATABASE) as database:
            for file in ("tables.sql", "load.sql"):
                database.execute(Path(file).read_text(encoding="utf-8"))
        assert materialize.main("more/fact_steps.sql", "more/fact_visits.sql") == 0
        return materialize.DATABASE


@pytest.fixture
def year(made, tmp_path, monkeypatch):
    """Return a copy of that database, so that no test can disturb another."""
    monkeypatch.chdir(LAB)
    monkeypatch.setattr(materialize, "DATABASE", shutil.copy(made, tmp_path / "year.duckdb"))
    return materialize.DATABASE


def ask(database: str, sql: str) -> list[tuple]:
    with duckdb.connect(database) as opened:
        return opened.execute(sql).fetchall()


def test_the_star_and_the_firms_own_tables_say_the_same(year):
    star = ask(year, """
        SELECT b.branch_code, count(*), sum(f.naira), sum(f.quantity)
        FROM fact_trades AS f JOIN dim_branch AS b ON b.branch_key = f.branch_key GROUP BY ALL ORDER BY ALL""")
    own = ask(year, """
        SELECT coalesce(h.branch_code, 'APP'), count(*), sum(t.quantity * t.price_ngn), sum(t.quantity)
        FROM trades AS t LEFT JOIN trade_branch AS h ON h.trade_id = t.trade_id GROUP BY ALL ORDER BY ALL""")
    assert star == own


def test_every_word_finds_the_same_total(year):
    totals = {ask(year, f"SELECT sum(f.commission_ngn) FROM fact_trades AS f JOIN {table} AS d ON d.{key} = f.{key}")[0]
              for table, key in (("dim_day", "day"), ("dim_client", "client_key"),
                                 ("dim_security", "security_key"), ("dim_branch", "branch_key"))}
    assert len(totals) == 1


def test_the_holdings_are_what_the_trades_have_left(year):
    last = ask(year, """
        SELECT c.client_no, s.symbol, h.quantity FROM fact_holdings AS h
        JOIN dim_client AS c ON c.client_key = h.client_key JOIN dim_security AS s ON s.security_key = h.security_key
        WHERE h.day = DATE '2026-11-30' ORDER BY ALL""")
    by_hand = ask(year, """
        SELECT client_no, symbol, sum(quantity) FROM (
            SELECT client_no, symbol, quantity FROM opening_holdings
            UNION ALL
            SELECT client_no, symbol, if(side = 'BUY', quantity, -quantity) FROM trades WHERE trade_date <= DATE '2026-11-30')
        GROUP BY ALL HAVING sum(quantity) > 0 ORDER BY ALL""")
    assert last == by_hand


def test_nobody_traded_on_a_day_without_trading(year):
    assert ask(year, "SELECT count(*) FROM fact_trades JOIN dim_day USING (day) WHERE NOT trading_day") == [(0,)]


def test_a_trading_day_after_a_holiday_counts_as_one(year):
    assert ask(year, """
        SELECT (SELECT trading_day_no FROM dim_day WHERE day = DATE '2026-03-23')
             - (SELECT trading_day_no FROM dim_day WHERE day = DATE '2026-03-18')""") == [(1,)]


@pytest.mark.parametrize(("table", "old", "new", "hint"), [
    ("dim_branch", "UNION ALL\nSELECT 0, 'APP', 'The app'\n", "", "branch_key is blank in 106 rows"),
    ("fact_trades", "max_by(commission_ngn, note_no) AS commission_ngn\n    FROM contract_notes\n    GROUP BY trade_id",
     "commission_ngn\n    FROM contract_notes", "one row is not one trade_id: 3 of them come more than once"),
    ("fact_trades", "LEFT JOIN trade_branch", "JOIN trade_branch", "naira adds up to 95,895,251.50"),
    ("dim_client", "FROM clients", "FROM clients WHERE client_no <> '0020981'", "client_key is blank in 26 rows"),
    ("dim_security", "FROM securities", "FROM securities WHERE false", "it is empty"),
    ("dim_security", "FROM securities", "FROM shares", "Table with name shares does not exist"),
])
def test_a_bad_table_changes_nothing(year, tmp_path, monkeypatch, capsys, table, old, new, hint):
    before = [ask(year, f"FROM {name} ORDER BY ALL") for name in NAMES]
    (tmp_path / "star").mkdir()
    for file in (LAB / "star").iterdir():
        text = file.read_text(encoding="utf-8")
        if file.stem == table:
            assert old in text
            text = text.replace(old, new)
        (tmp_path / "star" / file.name).write_text(text, encoding="utf-8")
    monkeypatch.setattr(materialize, "ORDER", tmp_path / "star/order.txt")
    assert materialize.main() == 1
    assert hint in capsys.readouterr().out
    assert [ask(year, f"FROM {name} ORDER BY ALL") for name in NAMES] == before


def test_a_row_that_points_at_nothing(year):
    with duckdb.connect(year) as database:
        wanted = materialize.read((LAB / "star/fact_trades.sql").read_text(encoding="utf-8"))
        database.execute("UPDATE fact_trades SET branch_key = 77 WHERE trade_id = 'T-1001'")
        assert materialize.faults(database, wanted) == ["branch_key points at nothing in dim_branch, in 1 rows"]


def test_the_two_samples(year):
    with duckdb.connect(year) as database:
        assert "One row was taken out" in fault((LAB / "sample/first_try.sql").read_text(encoding="utf-8"), database)
        assert fault((LAB / "sample/client_months.sql").read_text(encoding="utf-8"), database) == ""
        assert database.execute("SELECT count(*) FROM duckdb_tables() WHERE table_name = 'client_months'").fetchone() == (0,)


@pytest.mark.parametrize(("line", "hint"), [
    ("-- one row is: month, client_key\n", "the first lines have to say"),
    ("-- points at: client_key in dim_client\n", "points at no other table"),
])
def test_a_line_is_missing(year, line, hint):
    good = (LAB / "sample/client_months.sql").read_text(encoding="utf-8")
    with duckdb.connect(year) as database:
        assert hint in fault(re.sub(re.escape(line), "", good), database)
