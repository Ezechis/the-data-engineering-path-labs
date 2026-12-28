"""What the fetcher promises, checked against a publisher that misbehaves."""

from datetime import date
from pathlib import Path

import cbn_day
import publisher
import pytest

from fetcher import FetchError, NotPublished, Settings, SettingsError, download_day, read_settings, save
from fetcher.__main__ import main

MONDAY = date(2025, 1, 13)
SATURDAY = date(2025, 1, 18)


def test_a_good_day_is_saved_byte_for_byte(site, tmp_path):
    path, written = download_day(MONDAY, Settings(f"{site}/rates"), tmp_path)
    assert written
    assert path.read_bytes() == (publisher.SOURCE / "2025-01-13.csv").read_bytes()
    assert [file.name for file in tmp_path.iterdir()] == ["2025-01-13.csv"]


def test_the_same_day_again_changes_nothing(site, tmp_path):
    settings = Settings(f"{site}/rates")
    download_day(MONDAY, settings, tmp_path)
    assert download_day(MONDAY, settings, tmp_path) == (tmp_path / "2025-01-13.csv", False)


def test_a_busy_server_is_asked_again_after_longer_waits(site, tmp_path):
    waits = []
    download_day(MONDAY, Settings(f"{site}/busy"), tmp_path, sleep=waits.append)
    assert waits == [1, 2]


def test_the_tries_run_out(site, tmp_path):
    waits = []
    with pytest.raises(FetchError, match="gave up after 2 tries: the server said 503"):
        download_day(MONDAY, Settings(f"{site}/busy", tries=2), tmp_path, sleep=waits.append)
    assert waits == [1]


def test_nothing_published_is_not_asked_for_again(site, tmp_path):
    waits = []
    with pytest.raises(NotPublished):
        download_day(SATURDAY, Settings(f"{site}/rates"), tmp_path, sleep=waits.append)
    assert waits == []


def test_a_closed_door_is_not_knocked_on_again(site, tmp_path):
    waits = []
    with pytest.raises(FetchError, match="403"):
        download_day(MONDAY, Settings(f"{site}/closed"), tmp_path, sleep=waits.append)
    assert waits == []


def test_a_slow_server_is_not_waited_for_for_ever(site, tmp_path):
    with pytest.raises(FetchError, match="no answer within 0.3 s"):
        download_day(MONDAY, Settings(f"{site}/slow", timeout=0.3, tries=1), tmp_path)


def test_half_a_file_is_never_saved(site, tmp_path):
    waits = []
    with pytest.raises(FetchError, match="the connection was lost"):
        download_day(MONDAY, Settings(f"{site}/cut", tries=2), tmp_path, sleep=waits.append)
    assert waits == [1]
    assert list(tmp_path.iterdir()) == []


def test_a_stop_before_the_end_leaves_nothing_under_the_real_name(tmp_path, monkeypatch):
    def stop(*words):
        raise KeyboardInterrupt

    monkeypatch.setattr(Path, "replace", stop)
    with pytest.raises(KeyboardInterrupt):
        save(b"a whole file", tmp_path / "2025-01-13.csv")
    assert not (tmp_path / "2025-01-13.csv").exists()


def test_a_server_that_cannot_prove_who_it_is_is_refused(site, tmp_path):
    waits = []
    address = site.replace("http:", "https:")  # this publisher has no certificate to show
    with pytest.raises(FetchError, match="could not prove who it is"):
        download_day(MONDAY, Settings(f"{address}/rates"), tmp_path, sleep=waits.append)
    assert waits == []


def test_the_key_opens_the_private_door(site, tmp_path):
    with pytest.raises(FetchError, match="401"):
        download_day(MONDAY, Settings(f"{site}/private", tries=1), tmp_path)
    download_day(MONDAY, Settings(f"{site}/private", key=publisher.LAB_KEY), tmp_path)


def test_the_key_is_never_shown():
    assert "do-not-print-me" not in repr(Settings("http://example.com", key="do-not-print-me"))


def test_a_missing_address_is_said_plainly(monkeypatch):
    monkeypatch.delenv("RATES_URL", raising=False)
    with pytest.raises(SettingsError, match="RATES_URL is not set"):
        read_settings()


@pytest.mark.parametrize(
    ("behaviour", "day", "code"),
    [("rates", "2025-01-13", 0), ("rates", "2025-01-18", 3), ("closed", "2025-01-13", 1)],
)
def test_the_exit_code_says_what_happened(site, tmp_path, monkeypatch, behaviour, day, code):
    monkeypatch.setenv("RATES_URL", f"{site}/{behaviour}")
    monkeypatch.setenv("RATES_TRIES", "1")
    assert main([day, "--into", str(tmp_path)]) == code


def test_one_day_is_picked_out_of_the_list(site, tmp_path, monkeypatch):
    monkeypatch.setenv("RATES_URL", f"{site}/list")
    monkeypatch.chdir(tmp_path)
    assert cbn_day.main(["2025-01-15"]) == 0
    made = Path("work/cbn_2025-01-15.csv").read_bytes()
    assert made == (publisher.SOURCE / "2025-01-15.csv").read_bytes()
    assert Path("raw/cbn_2025-01-15.json").exists()


def test_a_day_that_is_not_in_the_list(site, tmp_path, monkeypatch):
    monkeypatch.setenv("RATES_URL", f"{site}/list")
    monkeypatch.chdir(tmp_path)
    assert cbn_day.main(["2025-01-18"]) == 3
    assert not Path("work").exists()
