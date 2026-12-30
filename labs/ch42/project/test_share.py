"""What is shared says the same as the database, whole or not at all, and nothing about a client."""

import duckdb
import pytest
import share


@pytest.fixture
def database(tmp_path, monkeypatch):
    """A small database with the tables that are shared, and one that is not."""
    monkeypatch.chdir(tmp_path)
    with duckdb.connect("small.duckdb") as connection:
        connection.execute("""
            CREATE TABLE rate_once AS
                SELECT DATE '2025-12-01' + (i // 2)::INTEGER AS rate_date, ['US DOLLAR', 'EURO'][1 + i % 2] AS currency, 1400 + i AS central
                FROM range(120) t(i);
            CREATE TABLE prices AS SELECT DATE '2026-01-02' AS day, 'BETAOIL' AS symbol, 96.05 AS close, 1200 AS volume;
            CREATE TABLE inflation AS SELECT DATE '2025-12-01' AS month, 'all' AS basket, 'a year ago' AS compared_with, 21.5 AS percent;
            CREATE TABLE wide_trades AS SELECT * FROM (VALUES
                ('T-1', DATE '2026-01-01', 'Lagos', 'Mr Okonkwo', 100, 1), ('T-2', DATE '2026-01-01', 'Lagos', 'Mr Okonkwo', 50, NULL),
                ('T-3', DATE '2026-02-01', 'Kano', 'Mr Okonkwo', 30, 3)) AS t (trade_id, month, branch, client, naira, commission_ngn);
            CREATE TABLE clients AS SELECT '0004127' AS client_no, 'Mr Okonkwo' AS name;
        """)
    return "small.duckdb"


def test_the_shared_rates_are_those_of_the_database(database):
    share.share(database)
    with duckdb.connect(database, read_only=True) as connection:
        ours = connection.execute("SELECT rate_date, currency, central FROM rate_once ORDER BY ALL").fetchall()
        theirs = connection.execute("SELECT * FROM 'share/rates.parquet' ORDER BY ALL").fetchall()
    assert ours == theirs


def test_every_way_has_the_same_rows(database, tmp_path):
    with duckdb.connect(database, read_only=True) as connection:
        found = []
        for number, way in enumerate(share.WAYS):
            share.lay_down(connection, way, tmp_path / str(number))
            found.append(connection.execute(f"SELECT rate_date, currency, central FROM '{(tmp_path / str(number)).as_posix()}/**/*.parquet' ORDER BY ALL").fetchall())
    assert len(found[0]) == 120 and all(rows == found[0] for rows in found)


def test_nothing_about_a_client_is_shared(database):
    share.share(database)
    assert sorted(file.name for file in share.SHARED.iterdir()) == ["branch_months.parquet", "inflation.parquet", "prices.parquet", "rates.parquet"]
    for file in share.SHARED.iterdir():
        columns = [row[0] for row in duckdb.execute(f"DESCRIBE FROM '{file.as_posix()}'").fetchall()]
        assert not [column for column in columns if "client" in column or "name" in column or "trade_id" in column]


def test_a_branch_and_a_month_are_there_once_with_everything_in_them(database):
    share.share(database)
    rows = duckdb.execute("SELECT branch, month::VARCHAR, trades, naira, commission_ngn FROM 'share/branch_months.parquet'").fetchall()
    assert rows == [("Kano", "2026-02-01", 1, 30, 3), ("Lagos", "2026-01-01", 2, 150, 1)]


def test_if_it_fails_the_old_file_stays(database, monkeypatch):
    share.share(database)
    before = (share.SHARED / "rates.parquet").read_bytes()
    monkeypatch.setitem(share.TABLES, "rates", ("SELECT nothing FROM nowhere", "nothing"))
    with pytest.raises(duckdb.Error):
        share.share(database)
    assert (share.SHARED / "rates.parquet").read_bytes() == before


def test_a_column_that_others_rely_on_does_not_go(database, monkeypatch):
    monkeypatch.setitem(share.TABLES, "rates", ("SELECT rate_date, currency, central AS naira FROM rate_once", "currency, rate_date"))
    with pytest.raises(SystemExit, match="REFUSED: rates.parquet would have no column central"):
        share.share(database)
    assert not share.SHARED.exists()


def test_a_new_column_beside_the_old_one_is_welcome(database, monkeypatch):
    monkeypatch.setitem(share.TABLES, "rates", ("SELECT rate_date, currency, central, central AS naira FROM rate_once", "currency, rate_date"))
    share.share(database)
    assert duckdb.execute("SELECT count(*) FROM 'share/rates.parquet' WHERE central = naira").fetchone() == (120,)


def test_the_table_for_the_page_can_be_made(database, capsys):
    share.measure(database)
    lines = capsys.readouterr().out.splitlines()
    assert len(lines) == 1 + len(share.WAYS) and "2 files" in lines[-1]
