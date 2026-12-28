"""Is there exactly one line for each client and day, and does the history still say what every list said?"""

import random
import shutil
from datetime import date, timedelta
from pathlib import Path

import duckdb
import history
import materialize
import pytest
from history import BEGINNING, OPEN_END, Line, Slip, change, make
from yours import fault

LAB = Path(__file__).parent.parent
FIRST, SECOND, THIRD = date(2026, 2, 2), date(2026, 4, 1), date(2026, 7, 1)


def row(number: str, city: str = "Uyo", name: str = "Ini", risk: str = "2") -> dict:
    return {"client_no": number, "name": name, "city": city, "risk_profile": risk}


def on(lines: list[Line], day: date) -> list[Line]:
    """Return the lines that are valid on a day."""
    return [line for line in lines if line.valid_from <= day < line.valid_until]


def test_a_move_ends_one_line_and_begins_another():
    lines, _ = make([(FIRST, [row("1")]), (SECOND, [row("1", "Jos")])], [])
    assert [(line.city, line.valid_from, line.valid_until) for line in lines] == [
        ("Uyo", BEGINNING, SECOND), ("Jos", SECOND, OPEN_END)]


def test_a_slip_says_since_when():
    slip = Slip("1", "city", "Jos", date(2026, 3, 14), date(2026, 3, 17))
    lines, _ = make([(FIRST, [row("1")]), (SECOND, [row("1", "Jos")])], [slip])
    assert lines[1].valid_from == date(2026, 3, 14)


def test_a_slip_knows_what_no_list_has_seen():
    there, back = (Slip("1", "city", city, day, day) for city, day in (("Jos", date(2026, 2, 10)), ("Uyo", date(2026, 3, 1))))
    lines, _ = make([(FIRST, [row("1")]), (SECOND, [row("1")])], [there, back])
    assert [line.city for line in lines] == ["Uyo", "Jos", "Uyo"]


def test_a_name_is_written_over_in_every_line():
    lines, _ = make([(FIRST, [row("1")]), (SECOND, [row("1", "Jos", "Inni")]), (THIRD, [row("1", "Jos")])], [])
    assert [(line.name, line.city) for line in lines] == [("Ini", "Uyo"), ("Ini", "Jos")]


def test_the_same_list_twice_changes_nothing():
    lists = [(FIRST, [row("1")]), (SECOND, [row("1", "Jos")])]
    assert make(lists, [])[0] == make([*lists, (THIRD, lists[1][1])], [])[0]


def test_a_client_who_is_missing_is_named_and_kept():
    lines, reports = make([(FIRST, [row("1"), row("2")]), (SECOND, [row("1")])], [])
    assert len(on(lines, THIRD)) == 2
    assert reports[1][2] == ["2 is not on this list. Somebody has to say why"]


def test_a_change_from_before_the_last_line_is_refused():
    lines = change([Line(**row("1"), valid_from=BEGINNING)], "city", "Jos", SECOND)
    with pytest.raises(ValueError, match="Look at it by hand"):
        change(lines, "city", "Aba", FIRST)


@pytest.mark.parametrize("seed", range(50))
def test_any_lists_make_a_history_without_gaps(seed):
    dice = random.Random(seed)
    lists, day = [], date(2026, 2, 2)
    clients = {str(number): row(str(number)) for number in range(1, 6)}
    for _ in range(8):
        lists.append((day, [dict(client) for client in clients.values()]))
        day += timedelta(days=dice.randint(1, 40))
        for client in clients.values():
            client["city"] = dice.choice(["Uyo", "Jos", "Aba"])
            client["risk_profile"] = dice.choice("123")
        clients[str(len(clients) + 1)] = row(str(len(clients) + 1))
    lines, _ = make(lists, [])
    for list_day, rows in lists:
        said = {(client["client_no"], client["city"], client["risk_profile"]) for client in rows}
        valid = [(line.client_no, line.city, line.risk_profile) for line in on(lines, list_day)]
        assert len(valid) == len(said) and set(valid) == said
    for one, following in zip(lines, lines[1:], strict=False):
        if one.client_no == following.client_no:
            assert one.valid_until == following.valid_from and one.city + one.risk_profile != following.city + following.risk_profile
        else:
            assert one.valid_until == OPEN_END


@pytest.fixture(scope="module")
def made(tmp_path_factory):
    """Make one database, with the history and the star in it."""
    with pytest.MonkeyPatch.context() as patch:
        patch.chdir(LAB)
        path = str(tmp_path_factory.mktemp("made") / "year.duckdb")
        patch.setattr(history, "DATABASE", path)
        patch.setattr(materialize, "DATABASE", path)
        with duckdb.connect(history.DATABASE) as database:
            for file in ("tables.sql", "load.sql"):
                database.execute(Path(file).read_text(encoding="utf-8"))
        assert history.main() == 0 and materialize.main() == 0
        return history.DATABASE


def test_january_stays_as_it_was_reported(made):
    with duckdb.connect(made, read_only=True) as database:
        reported = database.execute("""
            SELECT c.city, sum(t.quantity * t.price_ngn) FROM trades AS t
            JOIN client_lists AS c ON c.client_no = t.client_no AND c.list_day = DATE '2026-02-02'
            WHERE t.trade_date < DATE '2026-02-01' GROUP BY ALL ORDER BY ALL""").fetchall()
        now = database.execute("""
            SELECT c.city, sum(f.naira) FROM fact_trades AS f JOIN dim_client AS c ON c.client_key = f.client_key
            WHERE f.day < DATE '2026-02-01' GROUP BY ALL ORDER BY ALL""").fetchall()
    assert now == reported


@pytest.mark.parametrize(("old", "new", "hint"), [
    ("\n                       AND t.trade_date >= c.valid_from AND t.trade_date < c.valid_until", "", "one row is not one trade_id"),
    ("t.trade_date < c.valid_until", "t.trade_date <= c.valid_until", "one row is not one trade_id: 2 of them"),
])
def test_a_careless_join_is_refused(made, tmp_path, monkeypatch, capsys, old, new, hint):
    monkeypatch.chdir(LAB)
    monkeypatch.setattr(materialize, "DATABASE", shutil.copy(made, tmp_path / "year.duckdb"))
    shutil.copytree(LAB / "star", tmp_path / "star")
    text = (tmp_path / "star/fact_trades.sql").read_text(encoding="utf-8")
    assert old in text
    (tmp_path / "star/fact_trades.sql").write_text(text.replace(old, new), encoding="utf-8")
    monkeypatch.setattr(materialize, "ORDER", tmp_path / "star/order.txt")
    assert materialize.main() == 1
    assert hint in capsys.readouterr().out


def test_the_two_samples():
    assert "2026-03-14" in fault((LAB / "sample/first_try.sql").read_text(encoding="utf-8"))
    assert fault((LAB / "sample/clients_on.sql").read_text(encoding="utf-8")) == ""


@pytest.mark.parametrize(("old", "new", "day"), [
    ("DATE '2026-03-15' < valid_until", "is_newest", "2026-03-13"),
    ("count(*)", "count(DISTINCT client)", "2026-12-28"),
    ("DATE '2026-03-15' >= valid_from", "true OR DATE '2026-03-15' IS NULL", "2026-03-13"),
])
def test_other_first_tries(old, new, day):
    good = (LAB / "sample/clients_on.sql").read_text(encoding="utf-8")
    assert old in good
    assert day in fault(good.replace(old, new))
