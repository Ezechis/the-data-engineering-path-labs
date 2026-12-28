"""Whatever the layout, the answer stays the same."""

import random
from pathlib import Path

import bits
import compact
import duckdb
import layouts
import make_trades
import pack
import pytest
import two_ways

SOME = 2_000


@pytest.fixture(scope="module")
def rows():
    """The first trades, as the CSV file has them."""
    return [dict(zip(make_trades.COLUMNS, map(str, row))) for row in make_trades.trades()[:SOME]]


@pytest.fixture()
def lean(tmp_path, monkeypatch):
    """A folder of its own, with a small file of trades from all three months."""
    monkeypatch.chdir(tmp_path)
    (tmp_path / "work").mkdir()
    duckdb.sql("COPY (SELECT i AS trade_no, DATE '2026-01-01' + (i * 89 // 5999)::INTEGER AS traded_on, TIME '10:00:00' + to_seconds(i % 14000) AS clock, "
               "['ALPHABANK', 'EKOPOWER', 'KANOTEX'][1 + i * 7 % 3] AS symbol, 'B' AS side, i % 500 + 1 AS quantity, "
               "(i % 90 + 1)::DECIMAL(10, 2) AS price, printf('%07d', i * 31 % 1400) AS client_no FROM range(6000) t(i)) "
               "TO 'work/lean.parquet'")


@pytest.mark.parametrize("largest", [1, 2, 255, 256, 5_000, 1_000_000])
def test_small_numbers_come_out_as_they_went_in(largest):
    chance = random.Random(largest)
    numbers = [largest, 0, *(chance.randrange(largest + 1) for _ in range(500))]
    packed, each, many = bits.pack(numbers)
    assert bits.unpack(packed, each, many) == numbers
    assert len(packed) <= (many + 80) * each / 8


def test_a_list_can_be_unpacked(rows):
    symbols = [row["symbol"] for row in rows]
    names, *packed = pack.as_list(symbols)
    assert [names[place] for place in bits.unpack(*packed)] == symbols


def test_runs_can_be_unpacked(rows):
    days = [row["traded_on"] for row in rows]
    runs = pack.as_runs(days)
    assert [day for day, times in runs for _ in range(times)] == days
    assert len(runs) == 1


def test_steps_can_be_unpacked(rows):
    numbers = [pack.as_number(row["clock"]) for row in rows]
    first, smallest, *packed = pack.as_steps(numbers)
    found = [first]
    for step in bits.unpack(*packed):
        found.append(found[-1] + smallest + step)
    assert found == numbers


def test_rows_and_columns_give_the_same_report(rows, tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    march = [row | {"traded_on": "2026-03-31"} if number % 3 else row for number, row in enumerate(rows)]
    two_ways.write_both(march)
    by_row, by_column = two_ways.Reader(), two_ways.Reader()
    assert two_ways.report_by_row(by_row) == two_ways.report_by_column(by_column) != {}
    assert by_column.bytes < by_row.bytes / 3


def test_splitting_and_joining_gives_the_same_rows(tmp_path, monkeypatch):
    split = (Path(__file__).parent.parent / "split.sql").read_text(encoding="utf-8").split("-- Step 2")[0]
    monkeypatch.chdir(tmp_path)
    (tmp_path / "work").mkdir()
    duckdb.sql("COPY (SELECT i AS trade_no, i % 7 AS quantity, 'remark ' || i AS remark FROM range(5000) t(i)) TO 'work/trades.parquet'")
    duckdb.execute(split).fetchall()
    together = duckdb.sql("SELECT * FROM 'work/lean.parquet' JOIN 'work/remarks.parquet' USING (trade_no) ORDER BY trade_no").fetchall()
    assert together == duckdb.sql("SELECT * FROM 'work/trades.parquet' ORDER BY trade_no").fetchall()


def test_every_layout_gives_the_same_answers(lean):
    for layout in layouts.LAYOUTS:
        layouts.write(layout)
    for question in layouts.QUESTIONS:
        assert len({tuple(layouts.answer(layout, question)) for layout in layouts.LAYOUTS}) == 1


def test_the_count_of_blocks_agrees_with_duckdb(lean, monkeypatch):
    monkeypatch.setattr(layouts, "BLOCK", "ROW_GROUP_SIZE 2048")
    for layout in layouts.LAYOUTS:
        layouts.write(layout)
        for question, (asked, first, last, _, _) in layouts.QUESTIONS.items():
            opened, every, _ = layouts.needed(layout, question)
            plan = "\n".join(row[1] for row in duckdb.sql(
                f"EXPLAIN ANALYZE SELECT sum(quantity) FROM '{layouts.place(layout).as_posix()}/**/*.parquet' WHERE {asked} BETWEEN '{first}' AND '{last}'").fetchall())
            assert f"Row Groups Scanned: {opened} / {every}" in plan


def test_putting_files_together_loses_nothing(lean):
    compact.arrive()
    everything = f"SELECT * FROM '{compact.FOLDER}/*.parquet' ORDER BY trade_no"
    before = duckdb.sql(everything).fetchall()
    for month in ("2026-01", "2026-02", "2026-03"):
        compact.compact(month)
    assert duckdb.sql(everything).fetchall() == before
    assert len(list(compact.FOLDER.iterdir())) == 3


def test_a_reader_at_the_wrong_moment_counts_january_twice(lean):
    compact.arrive()
    count = lambda: duckdb.sql(f"SELECT count(*) FROM '{compact.FOLDER}/*.parquet' WHERE month(traded_on) = 1").fetchall()[0][0]
    january, seen = count(), []
    compact.compact("2026-01", watch=lambda when: seen.append(count()))
    assert seen == [2 * january] and count() == january
