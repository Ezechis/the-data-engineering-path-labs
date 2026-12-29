"""The graph finds an order that works, and the list of 36.1 does not."""

import shutil
import subprocess
import sys
from datetime import date
from graphlib import TopologicalSorter
from pathlib import Path

import duckdb
import pytest

LAB = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(LAB))
import evening  # noqa: E402
import graph  # noqa: E402

LAST_DAYS = "SELECT (SELECT max(day) FROM sales_page), (SELECT max(day) FROM app_page)"


@pytest.fixture
def queries():
    return graph.read(str(LAB / "models"))


def run(folder, *words):
    return subprocess.run([sys.executable, *words], cwd=folder, capture_output=True, text=True, encoding="utf-8")


@pytest.fixture
def friday(tmp_path):
    """Return a copy of the lab on the evening of Friday, 15 January."""
    folder = tmp_path / "lab"
    shutil.copytree(LAB, folder, ignore=shutil.ignore_patterns("*.duckdb", "target", "logs", "project"))
    assert run(folder, "evening.py", "2027-01-15").returncode == 0
    assert run(folder, "make.py", "newest_trades", "sales_lines", "sales_page", "app_page").returncode == 0
    return folder


def last_days(folder):
    with duckdb.connect(folder / "store.duckdb", read_only=True) as store:
        return store.execute(LAST_DAYS).fetchone()


def test_each_table_comes_after_everything_that_it_needs(queries):
    needed = graph.graph_of(queries)
    order = list(TopologicalSorter(needed).static_order())
    assert sorted(order) == sorted(queries)
    assert all(order.index(first) < order.index(name) for name in order for first in needed[name])


def test_the_files_say_ref_and_are_otherwise_the_same(queries):
    names = {file.stem: file.read_text(encoding="utf-8") for file in (LAB / "tables").glob("*.sql")}
    first = {name: text for name, text in queries.items() if "config(" not in text}
    assert {name: graph.with_names(text) for name, text in first.items()} == {name: names[name] for name in first}


def test_above_and_below_are_two_ways_to_read_the_same_arrows(queries):
    needed = graph.graph_of(queries)
    assert graph.above("app_page", needed) == {"sales_lines", "newest_trades"}
    assert graph.below("newest_trades", needed) == {"sales_lines", "sales_page", "app_page"}
    assert all((a in graph.above(b, needed)) == (b in graph.below(a, needed)) for a in needed for b in needed)


def test_the_list_leaves_one_page_a_day_behind_and_the_second_run_hides_it(friday):
    run(friday, "evening.py", "2027-01-18")
    run(friday, "make.py")
    assert last_days(friday) == (date(2027, 1, 18), date(2027, 1, 15))
    run(friday, "make.py")
    assert last_days(friday) == (date(2027, 1, 18), date(2027, 1, 18))


def test_the_graph_needs_one_run(friday):
    run(friday, "evening.py", "2027-01-18")
    assert run(friday, "graph.py", "make").returncode == 0
    assert last_days(friday) == (date(2027, 1, 18), date(2027, 1, 18))


def test_from_nothing_the_list_fails_and_the_graph_does_not(friday):
    run(friday, "evening.py", "2027-01-15", "--in", "empty.duckdb")
    failed = run(friday, "make.py", "--in", "empty.duckdb")
    assert failed.returncode == 1 and "app_page: Catalog Error" in failed.stderr
    assert run(friday, "graph.py", "make", "--in", "empty.duckdb").returncode == 0


def test_a_circle_is_refused_before_anything_is_made(friday):
    answer = run(friday, "graph.py", "make", "--models", "circle")
    assert answer.returncode == 1 and answer.stdout.startswith("REFUSED: a circle.")
    assert last_days(friday) == (date(2027, 1, 15), date(2027, 1, 15))


def test_an_answer_goes_in_once():
    with duckdb.connect() as store:
        store.execute(evening.BEGIN)
        assert evening.put_in(store, date(2027, 1, 18)) == 13
        assert evening.put_in(store, date(2027, 1, 18)) == 0
