"""Every report is measured, and the slowest comes first."""

import sys
from pathlib import Path

import duckdb

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import how_long  # noqa: E402


def test_every_report_is_measured_and_the_slowest_comes_first(tmp_path):
    (tmp_path / "quick.sql").write_text("SELECT 1", encoding="utf-8")
    (tmp_path / "slow.sql").write_text("SELECT max(a.range * b.range) FROM range(3000) AS a, range(3000) AS b", encoding="utf-8")
    (tmp_path / "notes.txt").write_text("not a report", encoding="utf-8")
    result = how_long.measure(duckdb.connect(), tmp_path)
    assert [(name, rows) for name, seconds, rows in result] == [("slow", 1), ("quick", 1)]
