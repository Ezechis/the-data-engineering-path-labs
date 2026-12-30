"""The catalogue is as the files are, nobody is forgotten, and what it says about a column is true."""

import sys
from pathlib import Path

import duckdb
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import whose  # noqa: E402


@pytest.fixture(scope="module")
def project():
    return whose.Project()


def test_the_page_was_written_again(project):
    assert (project.folder / whose.PAGE).read_text(encoding="utf-8") == whose.page(project), "python src/whose.py page"


def test_every_table_has_a_sentence_and_somebody_who_answers(project):
    assert project.gaps() == []


def test_a_table_that_nobody_answers_for_is_named(project, monkeypatch):
    monkeypatch.setattr(project, "answers_for", lambda: {table: "Ada" for table in project.columns if table != "trades"} | {"old": "Ada"})
    assert project.gaps() == ["trades is not in docs/who-answers.csv", "old is in docs/who-answers.csv, and there is no such table"]


def test_somebody_who_reads_a_file_is_named_too(project):
    told = "\n".join(whose.whom(project, ("rate_once", "central")))
    assert "share/rates.parquet" in told and "reports/dollar_five.sql" in told and "Mr Adeniyi" in told


def test_a_column_that_is_not_there_is_refused(capsys):
    assert whose.main(["whom", "trades.price"]) == 1
    assert "there is no column trades.price" in capsys.readouterr().err


@pytest.mark.parametrize("table", ["trades", "dim_client", "rate_once"])
def test_what_it_says_is_what_happens(project, table):
    """Give each column another name for real, ask every question again, and compare."""
    def stops(question) -> bool:
        try:
            for tree in question.trees:
                empty.execute("EXPLAIN " + tree.sql(dialect="duckdb"))
            return False
        except duckdb.Error:
            return True

    with duckdb.connect() as empty:
        for name, columns in project.columns.items():
            empty.execute(f'CREATE TABLE "{name}" ({", ".join(f"{column} {kind}" for column, kind in columns.items())})')
        questions = [question for question in project.questions if table in question.asks and not stops(question)]
        assert len(questions) >= 4
        for column in project.columns[table]:
            empty.execute(f"ALTER TABLE {table} RENAME COLUMN {column} TO another_name")
            stopped = {question.name for question in questions if stops(question)}
            empty.execute(f"ALTER TABLE {table} RENAME COLUMN another_name TO {column}")
            assert stopped == {question.name for question in project.naming((table, column)) if question in questions}, column
