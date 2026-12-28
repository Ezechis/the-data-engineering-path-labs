"""The repaired questions are right on nasty rows, and the four checks see what they should."""

import sys
from pathlib import Path

import duckdb
import pytest

LAB = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(LAB))
import faults  # noqa: E402
import review  # noqa: E402


@pytest.mark.parametrize("rows", ["kind.sql", "nasty.sql"])
@pytest.mark.parametrize("name", review.BY_HAND["nasty.sql"])
def test_a_repaired_question_is_right(name, rows):
    assert review.answers("answers/eight", rows)[name] == review.BY_HAND[rows][name]


def test_kind_rows_notice_nothing_and_nasty_rows_notice_all():
    assert review.answers("eight", "kind.sql") == review.BY_HAND["kind.sql"]
    nasty = review.answers("eight", "nasty.sql")
    assert [name for name in nasty if nasty[name] == review.BY_HAND["nasty.sql"][name]] == []


@pytest.mark.parametrize("question, fault", [
    ("SELECT 1 AS a WHERE false", "there are no rows"),
    ("SELECT 1 AS a UNION ALL SELECT 1", "a comes more than once in 1 cases"),
    ("SELECT CAST(NULL AS INTEGER) AS a", "a is blank in 1 rows"),
    ("SELECT 7 AS a", "a adds up to 7, and should be 8"),
])
def test_each_check_finds_its_fault(question, fault):
    assert faults.faults(duckdb.connect(), question, "a", totals={"a": "SELECT 8"})[0] == fault


def test_a_lost_key_is_found_although_the_total_is_right():
    report = "SELECT * FROM (VALUES ('A', 500), ('A', 500)) AS r(trade_id, naira)"
    found = faults.faults(duckdb.connect(), report, "trade_id", totals={"naira": "SELECT 1000"},
                          everyone="SELECT * FROM (VALUES ('A'), ('B')) AS t(trade_id)")
    assert found == ["trade_id comes more than once in 1 cases", "trade_id is missing in 1 cases"]
