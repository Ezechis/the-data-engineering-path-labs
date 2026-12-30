"""What is this made of, and who gets some of it?

    python lineage.py tables                 every table, and what it is made of
    python lineage.py from TABLE.COLUMN      what is this value made of?
    python lineage.py into TABLE.COLUMN      where does it go?
    python lineage.py rows TABLE.COLUMN      which tables does it decide about, without being in them?
    python lineage.py asked TABLE.COLUMN [--in FILE] [--since DAY]     who has asked the database for it?
    python lineage.py whom TABLE.COLUMN      who has to be asked before it changes?
    python lineage.py event TABLE            the same, as a message that other programs can read
"""

import argparse
import csv
import json
import sys
from collections import defaultdict
from datetime import datetime
from pathlib import Path

import yaml

import recipes
from recipes import Column

SPEC, PRODUCER = "https://openlineage.io/spec", "https://example.com/labs/ch42/lineage.py"
WIDTH = 92


def dotted(column: Column) -> str:
    """Write a column as people do."""
    return ".".join(column)


def tree(column: Column, further, depth: int = 0) -> list[str]:
    """Write a column, and under it, further to the right, whatever comes next."""
    lines = ["    " * depth + dotted(column)]
    for other in sorted(further(column)):
        lines += tree(other, further, depth + 1)
    return lines


def made_of(column: Column) -> set[Column]:
    """Return what a value is made of, one step back."""
    recipe = recipes.all_recipes().get(column[0])
    return set(recipe.values[column[1]]) if recipe else set()


def who_asked(wanted: set[Column], file: str = "asked.csv", since: str = "") -> dict[str, list[str]]:
    """Look through the book of questions. Return who has asked for one of these columns, and when."""
    found = defaultdict(list)
    with open(file, encoding="utf-8", newline="") as book:
        for line in csv.DictReader(book):
            if line["asked_at"] >= since:
                recipe = recipes.can_answer(line["question"])
                if recipe and wanted & recipe.rows.union(*recipe.values.values()):
                    found[line["who"]].append(line["asked_at"])
    return dict(found)


def belongs_to(table: str) -> str:
    """Return who answers for a table."""
    return (yaml.safe_load(Path("labels.yml").read_text(encoding="utf-8")).get(table) or {}).get("belongs to", "NOBODY")


def whom(column: Column) -> list[str]:
    """Say who minds if the name changes, and who minds if the meaning does."""
    def people(tables: list[str], columns: set[Column]) -> list[str]:
        found = [f"    {table:15} {belongs_to(table)}" for table in tables]
        return found + [f"    a question by   {who}" for who in sorted(who_asked(columns))] or ["    nobody that we know of"]

    after = recipes.touched(column, rows_too=True)
    hanging = [table for table in recipes.order() if table in {name for name, _ in after}]
    return ["If it gets another NAME, this stops at once:", *people(recipes.names_it(column), {column}),
            "If it gets another MEANING, this goes on, and is wrong:", *people(hanging, after | {column})]


def event(table: str) -> dict:
    """Say in the words of OpenLineage that this table has been made, and of what. Time and number are always the same here."""
    recipe = recipes.all_recipes()[table]

    def field(column: Column, how: str) -> dict:
        return {"namespace": "the-firm", "name": column[0], "field": column[1], "transformations": [{"type": how}]}

    lineage = {
        "_producer": PRODUCER, "_schemaURL": f"{SPEC}/facets/1-2-0/ColumnLineageDatasetFacet.json",
        "fields": {name: {"inputFields": [field(column, "DIRECT") for column in sorted(values)]} for name, values in recipe.values.items()},
        "dataset": [field(column, "INDIRECT") for column in sorted(recipe.rows)]}
    inputs = sorted({name for name, _ in recipe.rows.union(*recipe.values.values())})
    return {
        "eventType": "COMPLETE", "eventTime": "2027-02-26T18:41:07+01:00",
        "producer": PRODUCER, "schemaURL": f"{SPEC}/2-0-2/OpenLineage.json",
        "run": {"runId": "0c9a42d1-6f1e-4b57-9d5e-2a6b1f4c8e42"}, "job": {"namespace": "the-firm", "name": f"build.{table}"},
        "inputs": [{"namespace": "the-firm", "name": name} for name in inputs],
        "outputs": [{"namespace": "the-firm", "name": table, "facets": {"columnLineage": lineage}}]}


def neat(value: object, depth: int = 0) -> str:
    """Write JSON so that whatever fits into one line stays in one line."""
    line, space = json.dumps(value), "  " * (depth + 1)
    if len(line) + 2 * depth <= WIDTH or not isinstance(value, dict | list):
        return line
    if isinstance(value, dict):
        parts, ends = [f"{json.dumps(key)}: {neat(inside, depth + 1)}" for key, inside in value.items()], "{}"
    else:
        parts, ends = [neat(inside, depth + 1) for inside in value], "[]"
    return ends[0] + "\n" + ",\n".join(space + part for part in parts) + "\n" + space[:-2] + ends[1]


def main(words: list[str] | None = None) -> int:
    """Answer one question about one column."""
    parser = argparse.ArgumentParser(prog="lineage")
    parser.add_argument("what", choices=["tables", "from", "into", "rows", "asked", "whom", "event"])
    parser.add_argument("name", nargs="?", default="")
    parser.add_argument("--in", dest="book", default="asked.csv")
    parser.add_argument("--since", default="")
    options = parser.parse_args(words)
    if options.what == "tables":
        for table in recipes.order():
            print(f"{table:15} is made of {', '.join(sorted(recipes.asks((recipes.TABLES / f'{table}.sql').read_text(encoding='utf-8'))))}")
        return 0
    if options.what == "event":
        print(neat(event(options.name)))
        return 0
    table, _, name = options.name.partition(".")
    if name not in recipes.columns_of().get(table, []):
        print(f"there is no {options.name}", file=sys.stderr)
        return 1
    column = (table, name)
    if options.what == "from":
        print("\n".join(tree(column, made_of)))
    elif options.what == "into":
        print("\n".join(tree(column, recipes.next_ones)))
    elif options.what == "rows":
        decided = [table for table, recipe in recipes.all_recipes().items() if column in recipe.rows]
        print(f"{options.name} decides about the rows of: {', '.join(decided) or 'nothing'}")
    elif options.what == "asked":
        found = who_asked({column}, options.book, options.since)
        for who, times in sorted(found.items()):
            print(f"{who}: {len(times)} times, last on {datetime.fromisoformat(max(times)):%A, %d %B, at %H:%M}")
        print("" if found else "nobody", end="" if found else "\n")
    else:
        print("\n".join(whom(column)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
