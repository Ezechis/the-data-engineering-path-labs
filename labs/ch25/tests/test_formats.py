"""What is kept is kept as it came, and what breaks an agreement does not get in."""

import json
import sys
from datetime import date
from pathlib import Path

import duckdb
import pytest

LAB = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(LAB))
import agree  # noqa: E402
import documents  # noqa: E402
import land  # noqa: E402

MONDAY, WEDNESDAY = date(2026, 3, 2), date(2026, 3, 4)
PRICES, PRICES_2 = str(LAB / "agreements" / "prices.json"), str(LAB / "agreements" / "prices_2.json")


@pytest.fixture(autouse=True)
def empty_folder(tmp_path, monkeypatch):
    """Do every test in an empty folder of its own."""
    monkeypatch.chdir(tmp_path)


def prices(text: str) -> str:
    """Write a small file of prices, and return its name."""
    Path("prices.csv").write_text(text, encoding="utf-8")
    return "prices.csv"


def test_a_file_is_kept_byte_for_byte():
    body = "no,name\r\n0004127,Bísí".encode("cp1252")
    place, is_new = land.keep(body, "accounts", MONDAY, "accounts.csv")
    assert (Path(place).read_bytes(), is_new) == (body, True)


def test_the_same_file_again_is_not_kept_twice():
    first, _ = land.keep(b"one", "accounts", MONDAY, "a.csv")
    assert land.keep(b"one", "accounts", MONDAY, "a.csv") == (first, False)
    assert len(land.register()) == 1


def test_another_file_for_the_same_day_replaces_nothing():
    first, _ = land.keep(b"one", "prices", WEDNESDAY, "a.csv")
    second, _ = land.keep(b"two", "prices", WEDNESDAY, "a.csv")
    assert (Path(first).read_bytes(), Path(second).read_bytes()) == (b"one", b"two")
    assert land.newest("prices") == {"2026-03-04": second}


def test_the_tenth_copy_is_newer_than_the_ninth():
    for number in range(1, 11):
        last, _ = land.keep(str(number).encode(), "prices", MONDAY, "a.csv")
    assert land.newest("prices") == {"2026-03-02": last}


def test_a_change_a_loss_and_a_stranger_are_all_seen():
    changed, _ = land.keep(b"one", "a", MONDAY, "a.csv")
    gone, _ = land.keep(b"two", "b", MONDAY, "b.csv")
    assert land.faults() == []
    Path(changed).chmod(0o644)
    Path(changed).write_bytes(b"One")
    Path(gone).chmod(0o644)
    Path(gone).unlink()
    Path("raw/notes.txt").write_text("hello", encoding="utf-8")
    assert land.faults() == [f"CHANGED: {changed}", f"GONE: {gone}", "NOBODY HAS REGISTERED: raw/notes.txt"]


@pytest.mark.parametrize("rows", [
    "day,symbol,volume\n2026-03-02,BETAOIL,1\n",
    "day,symbol,close,volume\n2026-03-02,BETAOIL,-,1\n",
    "day,symbol,close,volume\n2026-03-02,BETAOIL,,1\n",
    "day,symbol,close,volume\n2026-03-02,BETAOIL,97.455,1\n",
    "day,symbol,close,volume\n2026-03-02,BETAOIL,97.45,1.5\n",
    "day,symbol,close,volume\n02/03/2026,BETAOIL,97.45,1\n",
    "day,symbol,close,volume\n2026-03-02,Beta Oil,97.45,1\n",
    "day,symbol,close,volume\n",
], ids=["missing", "dash", "blank", "too exact", "half a share", "day first", "a name", "no lines"])
def test_what_breaks_the_agreement_is_refused_and_not_written(rows):
    assert agree.main(PRICES, prices(rows), "out.parquet") == 1
    assert not Path("out.parquet").exists()


def test_the_copy_has_the_agreed_types_and_nothing_else():
    file = prices("volume,symbol,day,close,board\n51000,BETAOIL,2026-03-02,97.45,Main\n")
    assert agree.main(PRICES, file, "out.parquet") == 0
    columns = [(name, kind) for name, kind, *_ in duckdb.execute("DESCRIBE FROM 'out.parquet'").fetchall()]
    assert columns == [("day", "DATE"), ("symbol", "VARCHAR"), ("close", "DECIMAL(12,2)"), ("volume", "BIGINT")]


@pytest.mark.parametrize("day", ["2026-03-02", "2026-03-03"])
def test_the_new_agreement_still_lets_the_old_files_in(day):
    assert agree.main(PRICES_2, str(LAB / "data" / "prices" / f"{day}.csv")) == 0


def test_a_document_that_breaks_a_rule_is_put_aside_with_the_reason():
    documents.main(str(LAB / "agreements" / "company.schema.json"), str(LAB / "data" / "companies.json"))
    good = Path("work/companies.jsonl").read_text(encoding="utf-8").splitlines()
    aside = json.loads(Path("aside/CHIBANK.json").read_text(encoding="utf-8"))
    assert (len(good), len(list(Path("aside").iterdir()))) == (4, 1)
    assert aside["why"] == ["dividends/1/per_share: 1.5 is not of type 'string'"]
