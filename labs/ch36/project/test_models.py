"""Every table of models/ says what it is, and a table that breaks its word stops the build."""

import json
from pathlib import Path

import duckdb
import yaml
from star import PLACE, PROJECT, make_the_star

ABOUT = yaml.safe_load((PROJECT / "models" / "about.yml").read_text(encoding="utf-8"))
SMALL = """
    CREATE TABLE trades AS FROM (VALUES ('T-1', 100), ('T-2', 50)) AS t (trade_id, naira);
    CREATE TABLE notes AS FROM (VALUES ('T-1', 1), ('T-1', 2), ('T-2', 3)) AS n (trade_id, note_no)"""
QUERIES = {
    "good": "SELECT trade_id, naira FROM trades",
    "twice": "SELECT trade_id, naira FROM trades JOIN notes USING (trade_id)",
    "short": "SELECT trade_id, naira FROM trades WHERE naira > 50",
    "hole": "SELECT trade_id, CASE trade_id WHEN 'T-1' THEN 150 END AS naira FROM trades",
}


def test_every_model_says_what_it_is_and_what_a_row_is():
    described = {model["name"]: model for model in ABOUT["models"]}
    assert set(described) == {path.stem for path in (PROJECT / "models").glob("*.sql")}
    for name, model in described.items():
        assert model["description"].startswith("One row for each"), name
        assert any("one_row_is" in check for check in model["data_tests"]), name


def test_a_table_that_is_not_what_it_says_stops_the_build(tmp_path):
    for folder in ("models", "work"):
        (tmp_path / folder).mkdir()
    with duckdb.connect(tmp_path / PLACE) as database:
        database.execute(SMALL)
    about = []
    for name, query in QUERIES.items():
        (tmp_path / "models" / f"{name}.sql").write_text(query, encoding="utf-8")
        (tmp_path / "models" / f"after_{name}.sql").write_text(f"FROM {{{{ ref('{name}') }}}}", encoding="utf-8")
        about.append({"name": name, "data_tests": [
            {"one_row_is": {"arguments": {"columns": ["trade_id"]}}},
            {"never_blank": {"arguments": {"columns": ["naira"]}}},
            {"adds_up": {"arguments": {"column": "naira", "to": "SELECT sum(naira) AS total FROM trades"}}}]})
    (tmp_path / "models" / "about.yml").write_text(yaml.safe_dump({"models": about}), encoding="utf-8")

    assert make_the_star(tmp_path).returncode == 1
    results = json.loads((tmp_path / "target" / "run_results.json").read_text(encoding="utf-8"))["results"]
    status = {result["unique_id"].split(".")[2]: result["status"] for result in results}
    assert {name for name, said in status.items() if name.startswith("after_") and said == "success"} == {"after_good"}
    failed = {name for name, said in status.items() if said == "fail"}
    assert {name.split("_" + table + "_")[0] + " " + table for name in failed for table in QUERIES if f"_{table}_" in name} == {
        "one_row_is twice", "adds_up twice", "adds_up short", "never_blank hole"}
