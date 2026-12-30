"""One book for every table. Whatever a program can find out is found out, and the rest comes from labels.yml.

    python catalogue.py page TABLE       everything about one table
    python catalogue.py find WORD        where is there something about this?
    python catalogue.py gaps             which table has no label, and which label has no table?
    python catalogue.py write            the whole book, as catalogue.md
"""

import argparse
import sys
from pathlib import Path

import duckdb
import yaml

import recipes
from lineage import who_asked


def labels() -> dict[str, dict]:
    """Read what people have written."""
    return yaml.safe_load(Path("labels.yml").read_text(encoding="utf-8"))


def page(database, table: str) -> list[str]:
    """Write the page of one table: what a person has said, what the recipes say, and what is in it now."""
    label, folder = labels().get(table, {}), recipes.TABLES / f"{table}.sql"
    made_of = sorted(recipes.asks(folder.read_text(encoding="utf-8"))) if folder.exists() else ["it comes from outside"]
    into = [other for other in recipes.order() if table in recipes.asks((recipes.TABLES / f"{other}.sql").read_text(encoding="utf-8"))]
    columns = database.execute("SELECT column_name, data_type FROM duckdb_columns() WHERE table_name = $t ORDER BY column_index", {"t": table}).fetchall()
    count, newest = database.execute(f"SELECT count(*), {'max(day)' if 'day' in dict(columns) else 'NULL'} FROM {table}").fetchone()
    asked = who_asked({(table, name) for name, _ in columns})
    agreed = [path.as_posix() for path in sorted(Path("contracts").glob("*.yaml")) if yaml.safe_load(path.read_text(encoding="utf-8"))["schema"][0]["name"] == table]
    return [f"{table}: {label.get('says', '(nobody has said)')}",
            f"  belongs to   {label.get('belongs to', 'NOBODY')}",
            f"  made of      {', '.join(made_of)}",
            f"  goes into    {', '.join(into) or 'no other table'}",
            f"  asked by     {', '.join(f'{who} ({len(times)})' for who, times in sorted(asked.items())) or 'nobody'}",
            f"  agreements   {', '.join(agreed) or 'none'}",
            f"  rows         {count}" + (f", the newest of {newest:%A}, {newest.day} {newest:%B}" if newest else ""),
            *(f"  {name:12} {kind:14} {(label.get('columns') or {}).get(name, '')}".rstrip() for name, kind in columns)]


def find(word: str) -> list[str]:
    """Look for a word in the names, and in what people have said."""
    found = []
    for table, columns in recipes.columns_of().items():
        label = labels().get(table, {})
        said = label.get("columns") or {}
        if word.lower() in f"{table} {label.get('says', '')}".lower():
            found.append(f"{table}: {label.get('says', '')}")
        found += [f"{table}.{name}: {said.get(name, '')}".rstrip(": ") for name in columns if word.lower() in f"{name} {said.get(name, '')}".lower()]
    return found


def gaps() -> list[str]:
    """Compare the labels with the tables, in both directions."""
    there, found = recipes.columns_of(), []
    for table in there:
        label = labels().get(table, {})
        found += [f"{table} has nothing under '{what}'" for what in ("says", "belongs to") if not label.get(what)]
    for table, label in labels().items():
        if table not in there:
            found.append(f"there is a label for {table}, and no such table")
        else:
            found += [f"there is a label for {table}.{name}, and no such column" for name in label.get("columns") or {} if name not in there[table]]
    return found


def main(words: list[str] | None = None) -> int:
    """Do what was asked."""
    parser = argparse.ArgumentParser(prog="catalogue")
    parser.add_argument("what", choices=["page", "find", "gaps", "write"])
    parser.add_argument("name", nargs="?", default="")
    options = parser.parse_args(words)
    if options.what == "find":
        print("\n".join(find(options.name)) or "nothing")
        return 0
    if options.what == "gaps":
        found = gaps()
        print("\n".join(found) or "every table has a label, and every label has a table")
        return 1 if found else 0
    with duckdb.connect("firm.duckdb", read_only=True) as database:
        if options.what == "page":
            print("\n".join(page(database, options.name)))
        else:
            pages = ["\n".join(["```text", *page(database, table), "```"]) for table in sorted(recipes.columns_of())]
            Path("catalogue.md").write_text("# What there is\n\n" + "\n\n".join(pages) + "\n", encoding="utf-8", newline="\n")
            print(f"catalogue.md has {len(pages)} pages")
    return 0


if __name__ == "__main__":
    sys.exit(main())
