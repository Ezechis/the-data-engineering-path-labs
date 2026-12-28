"""A copy that nobody has fetched is only a hope. These tests fetch it."""

import subprocess
from datetime import date
from pathlib import Path
from threading import Thread

import depot
import land
import publish
import pytest
import second_copy
from stock_book import Table
from visitor import Visitor


def commit(message: str, *files: str) -> None:
    """Commit these files, as a person called Test."""
    who = ["-c", "user.name=Test", "-c", "user.email=test@example.com"]
    subprocess.run(["git", "add", *files], check=True)
    subprocess.run(["git", *who, "commit", "-q", "-m", message], check=True)


@pytest.fixture
def address(tmp_path, monkeypatch):
    """A small project with two files in raw/, and a depot beside it."""
    ours = depot.open_depot(tmp_path / "stick", port=0)
    Thread(target=ours.serve_forever, daemon=True).start()
    project = tmp_path / "project"
    project.mkdir()
    monkeypatch.chdir(project)
    land.keep(b"one", "rates", date(2026, 3, 30), "a.json")
    land.keep(b"two", "rates", date(2026, 3, 31), "a.json")
    Path(".gitignore").write_text("raw/*\n!raw/arrived.csv\n", encoding="utf-8")
    subprocess.run(["git", "init", "-q"], check=True)
    commit("first", ".gitignore", "raw/arrived.csv")
    yield f"http://127.0.0.1:{ours.server_port}"
    ours.shutdown()
    ours.server_close()


def test_only_what_is_new_is_sent(address):
    copy = Visitor(second_copy.BUCKET, address)
    assert second_copy.send(copy) == (2, True)
    assert second_copy.send(copy) == (0, False)
    land.keep(b"three", "rates", date(2026, 4, 1), "a.json")
    assert second_copy.send(copy) == (1, False)


def said(capsys) -> list[str]:
    """Return what check has printed, without its first line. That one is always about the two files of raw/."""
    first, *rest = capsys.readouterr().out.splitlines()
    assert first == "files of raw/ fetched: 2, 6 bytes, all as they came"
    return rest


def test_a_commit_of_monday_is_not_in_the_copy_of_friday(address, capsys):
    copy = Visitor(second_copy.BUCKET, address)
    second_copy.send(copy)
    assert second_copy.check(copy) == 0
    assert said(capsys) == ["commits that are only here: 0", "files that are not committed: 0"]

    Path("report.sql").write_text("SELECT 1;", encoding="utf-8")
    assert second_copy.check(copy) == 1
    assert said(capsys) == ["commits that are only here: 0", "files that are not committed: 1", "    report.sql"]

    commit("the report of Monday", "report.sql")
    assert second_copy.check(copy) == 1
    many, commit_of_monday, unfinished = said(capsys)
    assert (many, unfinished) == ("commits that are only here: 1", "files that are not committed: 0")
    assert commit_of_monday.endswith(" the report of Monday")

    second_copy.send(copy)
    assert second_copy.check(copy) == 0


def test_a_damaged_history_is_found(address):
    copy = Visitor(second_copy.BUCKET, address)
    second_copy.send(copy)
    [history] = copy.names("history/")
    copy.put(history, copy.get(history)[:-30])
    with pytest.raises(ValueError, match="cannot be used"):
        second_copy.check(copy)


def test_everything_comes_back_on_an_empty_computer(address, tmp_path, monkeypatch):
    copy = Visitor(second_copy.BUCKET, address)
    second_copy.send(copy)
    [history] = copy.names("history/")
    bundle = tmp_path / "project.bundle"
    bundle.write_bytes(copy.get(history))
    subprocess.run(["git", "clone", "-q", str(bundle), str(tmp_path / "new")], check=True)
    monkeypatch.chdir(tmp_path / "new")
    assert len(land.faults()) == 2
    assert second_copy.back(copy) == 2
    assert land.faults() == []


def test_a_damaged_file_is_not_copied(address):
    file = Path("raw/rates/2026-03-30/1/a.json")
    file.chmod(0o644)
    file.write_bytes(b"0ne")
    with pytest.raises(ValueError, match="nothing is copied"):
        second_copy.send(Visitor(second_copy.BUCKET, address))


def test_a_damaged_copy_is_not_brought_back(address):
    copy = Visitor(second_copy.BUCKET, address)
    second_copy.send(copy)
    copy.put("raw/rates/2026-03-30/1/a.json", b"0ne")
    file = Path("raw/rates/2026-03-30/1/a.json")
    file.chmod(0o644)
    file.unlink()
    with pytest.raises(ValueError, match="not what came"):
        second_copy.back(copy)
    assert not file.exists()


def test_a_shared_table_gets_a_new_page_only_if_something_is_new(address):
    share = Visitor(publish.BUCKET, address)
    file = Path("rates.parquet")
    file.write_bytes(b"monday")
    assert publish.publish(share, file) == 1
    assert publish.publish(share, file) is None
    file.write_bytes(b"tuesday")
    assert publish.publish(share, file) == 2
    [name] = Table(share, "rates").files()
    assert share.get(name) == b"tuesday"
    assert share.get(Table(share, "rates").files(1)[0]) == b"monday"
