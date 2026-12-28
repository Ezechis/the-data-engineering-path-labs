"""The star: every file is in the order, and one bad table takes everything back."""

import sys
from pathlib import Path

import duckdb
import pytest

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT / "src"))
import materialize  # noqa: E402


def test_every_file_of_the_star_is_in_the_order_and_says_what_a_row_is():
    ordered = [PROJECT / file for file in materialize.the_star()]
    assert sorted(ordered) == sorted((PROJECT / "star").glob("*.sql"))
    assert all(materialize.read(file.read_text(encoding="utf-8")).key for file in ordered)


@pytest.fixture
def small(tmp_path, monkeypatch):
    """Return a small database with two trades, one of which has two notes, and a star of one table."""
    monkeypatch.chdir(tmp_path)
    Path("star").mkdir()
    Path("star/order.txt").write_text("fact\n", encoding="utf-8")
    with duckdb.connect("small.duckdb") as database:
        database.execute("""
            CREATE TABLE trades AS FROM (VALUES ('T-1', 100), ('T-2', 50)) AS t (trade_id, naira);
            CREATE TABLE notes AS FROM (VALUES ('T-1', 1), ('T-1', 2), ('T-2', 3)) AS n (trade_id, note_no);
            CREATE TABLE fact AS SELECT 'as it was' AS trade_id""")
    return Path("star/fact.sql")


@pytest.mark.parametrize(("query", "code", "left"), [
    ("SELECT trade_id, naira FROM trades", 0, ["T-1", "T-2"]),
    ("SELECT trade_id, naira FROM trades JOIN notes USING (trade_id)", 1, ["as it was"]),
    ("SELECT trade_id, naira FROM trades WHERE naira > 50", 1, ["as it was"]),
])
def test_a_table_that_is_not_what_it_says_never_takes_the_place_of_the_old_one(small, query, code, left):
    small.write_text("-- table: fact\n-- one row is: trade_id\n-- adds up: naira = SELECT sum(naira) FROM trades\n"
                     + query, encoding="utf-8")
    assert materialize.main("--in", "small.duckdb") == code
    with duckdb.connect("small.duckdb") as database:
        assert database.execute("SELECT trade_id FROM fact ORDER BY trade_id").fetchall() == [(name,) for name in left]
