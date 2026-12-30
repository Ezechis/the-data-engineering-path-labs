"""Hold what comes against what was agreed, and a new agreement against the old one.

    python contract.py check CONTRACT FILE...     has the sender kept to it?
    python contract.py compare OLD NEW            what is different, who could not live with it, and which number is right?

The contracts are written as the Open Data Contract Standard says. This program reads the part of it that we need.
"""

import argparse
import csv
import sys
from pathlib import Path

import duckdb
import yaml

OURS = [Path("contracts/dollar-1.0.0.yaml")]     # what we have promised to others
IN_SQL = {"date": "DATE", "string": "VARCHAR", "number": "DECIMAL(18, 4)", "integer": "BIGINT", "timestamp": "TIMESTAMP"}
RULES = {
    "rowCount": "SELECT count(*) FROM {table}",
    "duplicateValues": "SELECT count(*) - count(DISTINCT ({columns})) FROM {table}",
}


def read(path: Path) -> dict:
    """Read a contract."""
    return yaml.safe_load(path.read_text(encoding="utf-8"))


def columns(contract: dict) -> dict[str, dict]:
    """Return the columns that were agreed, by name."""
    return {column["name"]: column for column in contract["schema"][0]["properties"]}


def ready(contract: dict) -> str:
    """Return the time of day at which it has to be there, or nothing."""
    return next((line["value"][:5] for line in contract.get("slaProperties", []) if line["property"] == "timeOfAvailability"), "")


def hold_against(database, table: str, contract: dict) -> list[str]:
    """Return everything about a table that is not as agreed. BROKEN cannot be used. DOUBTFUL has to be looked at."""
    here = [name for name, *_ in database.execute(f"DESCRIBE {table}").fetchall()]
    agreed, found = columns(contract), []
    for name, rule in agreed.items():
        if name not in here:
            found.append(f"BROKEN    {name} is missing")
            continue
        blank, other = database.execute(f"""
            SELECT count(*) - count("{name}"), count("{name}") - count(TRY_CAST("{name}" AS {IN_SQL[rule["logicalType"]]})) FROM {table}""").fetchone()
        if other:
            found.append(f"BROKEN    {name} is no {rule['logicalType']} in {other} of the lines")
        if blank and rule.get("required"):
            found.append(f"DOUBTFUL  {name} is blank in {blank} of the lines")
    for rule in contract["schema"][0].get("quality", []):
        names = rule.get("arguments", {}).get("properties", [])
        if set(names) <= set(here):
            is_now = database.execute(RULES[rule["metric"]].format(table=table, columns=", ".join(names))).fetchone()[0]
            if is_now != rule["mustBe"]:
                found.append(f"DOUBTFUL  {rule['metric']} is {is_now}, and {rule['mustBe']} was agreed")
    return found + [f"new       {name}. The contract does not have it" for name in here if name not in agreed]


def check(contract: dict, files: list[Path]) -> int:
    """Look at one delivery after the other. Return how many cannot be used as they are."""
    with open(files[0].parent / "signs.txt", encoding="utf-8", newline="") as file:
        signs = {row["file"]: row["sign_at"] for row in csv.DictReader(file)}
    bad = 0
    for path in files:
        with duckdb.connect() as database:
            database.execute(f"CREATE TABLE came AS FROM read_csv('{path.as_posix()}', header = true, all_varchar = true)")
            found = hold_against(database, "came", contract)
        sign = signs.get(path.name, "")[11:16]
        if sign > ready(contract):
            found.insert(0, f"LATE      the sign was there at {sign}, and {ready(contract)} was agreed")
        bad += any(not line.startswith("new") for line in found)
        print("\n".join([f"{path.name}  {'as agreed' if not found else ''}".rstrip(), *(f"    {line}" for line in found)]))
    return bad


def compare(old: dict, new: dict) -> tuple[list[str], str]:
    """Return what is different, and the number that the new one should have."""
    before, after, found = columns(old), columns(new), []
    for name in before:
        if name not in after:
            found.append(f"breaks  {name} is gone")
        elif before[name]["logicalType"] != after[name]["logicalType"]:
            found.append(f"breaks  {name} was a {before[name]['logicalType']}, and is a {after[name]['logicalType']}")
        elif before[name].get("required") and not after[name].get("required"):
            found.append(f"breaks  {name} may be blank now")
    if ready(new) > ready(old):
        found.append(f"breaks  it comes at {ready(new)}, and not at {ready(old)}")
    rules = [{key: rule.get(key) for key in ("metric", "mustBe", "arguments")} for rule in new["schema"][0].get("quality", [])]
    for rule in old["schema"][0].get("quality", []):
        if {key: rule.get(key) for key in ("metric", "mustBe", "arguments")} not in rules:
            found.append(f"breaks  {rule['metric']} is no longer promised to be {rule['mustBe']}")
    found += [f"fits    {name} is new" for name in after if name not in before]
    first, second, _ = (int(part) for part in old["version"].split("."))
    if any(line.startswith("breaks") for line in found):
        return found, f"{first + 1}.0.0"
    return found, f"{first}.{second + 1}.0" if found else old["version"]


def promises_kept(database) -> list[str]:
    """Hold our own tables against what we have promised. build.py asks this before the new tables are used."""
    found = []
    for path in OURS:
        contract = read(path)
        table = contract["schema"][0]["name"]
        reader = ", ".join(f"{who['username']} ({who['role']})" for who in contract["team"]["members"][1:])
        broken = [line for line in hold_against(database, table, contract) if not line.startswith("new")]
        found += [*broken, f"          This was agreed with {reader}", f"          in {path.as_posix()}"] if broken else []
    return found


def main(words: list[str] | None = None) -> int:
    """Check, or compare. The exit code is 1 if somebody has to do something."""
    parser = argparse.ArgumentParser(prog="contract")
    parser.add_argument("what", choices=["check", "compare"])
    parser.add_argument("contract", type=Path)
    parser.add_argument("files", type=Path, nargs="+")
    options = parser.parse_args(words)
    if options.what == "check":
        return 1 if check(read(options.contract), options.files) else 0
    old, new = read(options.contract), read(options.files[0])
    found, number = compare(old, new)
    print("\n".join(found or ["nothing is different that a program could notice"]))
    right = new["version"] == number
    print(f"It calls itself {new['version']}. {'That is right' if right else f'It has to be {number}'}")
    return 0 if right else 1


if __name__ == "__main__":
    sys.exit(main())
