"""Do four models of one year say the same, and does the vault forget nothing?"""

import csv
from pathlib import Path

import change
import compare
import duckdb
import history
import materialize
import pytest
import vault
from yours import fault

LAB = Path(__file__).parent.parent
MORE = ["wide/wide_trades.sql", *(f"vault/{kind}_{name}.sql" for kind, names in (
    ("hub", ("client", "security", "branch", "trade")), ("link", ("trade",)),
    ("sat", ("client", "security", "branch", "trade", "note"))) for name in names)]


@pytest.fixture(scope="module")
def year(tmp_path_factory):
    """Make one database with all four models in it."""
    with pytest.MonkeyPatch.context() as patch:
        patch.chdir(LAB)
        path = str(tmp_path_factory.mktemp("made") / "year.duckdb")
        for module in (history, materialize, compare, change):
            patch.setattr(module, "DATABASE", path)
        with duckdb.connect(path) as database:
            for file in ("tables.sql", "load.sql"):
                database.execute(Path(file).read_text(encoding="utf-8"))
        assert history.main() == 0 and materialize.main(*MORE) == 0
        yield path


@pytest.mark.parametrize("question", ["1_branch", "2_city"])
def test_all_four_say_the_same(year, question):
    with duckdb.connect(year, read_only=True) as database:
        answers = [compare.answer(database, LAB / "questions" / question, model)[0] for model in compare.MODELS]
    assert answers[0] and all(rows == answers[0] for rows in answers)


def test_the_wide_table_does_not_know_who_never_traded(year):
    with duckdb.connect(year, read_only=True) as database:
        rows = [compare.answer(database, LAB / "questions/3_clients", model)[0][0][0] for model in compare.MODELS]
    assert rows == [12, 12, 11, 12]


def test_the_star_has_forgotten_the_first_note(year):
    with duckdb.connect(year, read_only=True) as database:
        rows = [compare.answer(database, LAB / "questions/4_first_note", model)[0] for model in compare.MODELS]
    assert rows[0] == rows[3] and rows[1] is None and rows[2] is None


def test_the_names_that_with_gives_are_no_tables():
    assert compare.tables_in("WITH a AS (SELECT 1 FROM trades) SELECT 1 FROM a JOIN clients JOIN trades") == 2


def test_a_change_leaves_nothing_behind(year, capsys):
    everything = "SELECT table_name, estimated_size, column_count FROM duckdb_tables() ORDER BY ALL"
    with duckdb.connect(year) as database:
        before = database.execute(everything).fetchall()
    assert change.main() == 0
    with duckdb.connect(year) as database:
        assert database.execute(everything).fetchall() == before


def test_sixteen_people(year):
    with duckdb.connect(year, read_only=True) as database:
        assert database.execute("""
            SELECT (SELECT count(*) FROM hub_client) - (SELECT count(*) FROM same_person)""").fetchone() == (16,)


def test_the_vault_takes_each_list_once_and_forgets_none(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(LAB)
    monkeypatch.setattr(vault, "DATABASE", str(tmp_path / "vault.duckdb"))
    vault.main()
    with duckdb.connect(vault.DATABASE) as database:
        before = database.execute("FROM sat_client ORDER BY ALL").fetchall()
    vault.main()
    with duckdb.connect(vault.DATABASE) as database:
        assert database.execute("FROM sat_client ORDER BY ALL").fetchall() == before
        for file in sorted(vault.LISTS.glob("*.csv")):
            with file.open(encoding="utf-8", newline="") as opened:
                said = [tuple(row.values()) for row in csv.DictReader(opened)]
            assert database.execute("""
                SELECT h.client_no, max_by(s.name, s.seen_on), max_by(s.city, s.seen_on), max_by(s.risk_profile, s.seen_on)
                FROM hub_client AS h JOIN sat_client AS s ON s.client_hk = h.client_hk
                WHERE s.seen_on <= CAST(? AS DATE) GROUP BY h.client_no ORDER BY h.client_no""", [file.stem]).fetchall() == said


def test_the_two_samples(year):
    with duckdb.connect(year) as database:
        first_try = fault((LAB / "sample/first_try.sql").read_text(encoding="utf-8"), database)
        assert first_try.startswith("city is different in") and "the star says Lagos, and your table says Abuja" in first_try
        assert fault((LAB / "sample/for_the_branches.sql").read_text(encoding="utf-8"), database) == ""


@pytest.mark.parametrize(("old", "new", "hint"), [
    ("JOIN dim_branch AS b ON b.branch_key = f.branch_key", "JOIN dim_branch AS b ON b.branch_key = f.branch_key AND b.branch_key > 0", "naira adds up"),
    ("b.branch, c.client, c.city, s.company, ", "", "never blank"),
    ("f.naira\n", "f.naira * 2 AS naira\n", "naira adds up"),
    ("f.day, b.branch", "f.day + 1 AS day, b.branch", "day is different in 300 trades"),
])
def test_a_wide_table_with_something_wrong(year, old, new, hint):
    good = (LAB / "sample/for_the_branches.sql").read_text(encoding="utf-8")
    assert old in good
    with duckdb.connect(year) as database:
        found = fault(good.replace(old, new), database)
    assert (hint in found) if hint != "never blank" else found
