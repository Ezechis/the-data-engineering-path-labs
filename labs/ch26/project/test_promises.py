"""Tests for the page of promises and the program that measures them."""

import re
from datetime import date
from pathlib import Path

import promises

PAGE = (Path(__file__).resolve().parents[1] / "docs" / "what-we-ask.md").read_text(encoding="utf-8")


def test_a_promise_is_kept_up_to_its_limit_and_not_beyond():
    promise = promises.Promise("Age", 5, "days", lambda: 0)
    assert promise.line(5).endswith("kept") and promise.line(5.1).endswith("BROKEN")


def test_the_age_is_counted_in_days():
    assert promises.days_old(date(2026, 12, 24), date(2026, 12, 29)) == 5


def test_the_page_and_the_program_promise_the_same():
    limits = re.findall(r"^\| [^|]+ \| (None|\d+)", PAGE, re.M)
    assert [0 if limit == "None" else int(limit) for limit in limits] == [promise.limit for promise in promises.PROMISES]


def test_the_page_says_what_is_broken():
    assert "## Not kept" in PAGE and "refused.csv" in PAGE
