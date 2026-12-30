"""Is it true, what the recipes say? Change every column for real, one after the other, and look what happens.

    python prove.py names        give each column another name. Which tables and questions stop?
    python prove.py values       put something else into each column. What comes out different at the other end?
"""

import csv
import sys

import duckdb

import build
import recipes
from lineage import who_asked

CHANGED = {"DATE": "{0} + 1", "VARCHAR": "{0} || '?'"}       # and every number: twice as much, and one more


def stops(database, question: str) -> bool:
    """Say whether a question can no longer be asked."""
    try:
        database.execute(f"EXPLAIN {question}")
        return False
    except duckdb.Error:
        return True


def names(database) -> str:
    """Rename each column, ask everything again, and compare with what the recipes had said."""
    with open("asked.csv", encoding="utf-8", newline="") as file:
        questions = {row["question"]: row["who"] for row in csv.DictReader(file)}
    sql = {table: (recipes.TABLES / f"{table}.sql").read_text(encoding="utf-8") for table in recipes.order()}
    columns = [(table, name) for table, all_of_them in recipes.columns_of().items() for name in all_of_them]
    stopped = said = both = 0
    for table, name in columns:
        database.execute(f"ALTER TABLE {table} RENAME COLUMN {name} TO another_name")
        real = {other for other, text in sql.items() if other != table and stops(database, text)}
        real |= {who for question, who in questions.items() if stops(database, question)}
        database.execute(f"ALTER TABLE {table} RENAME COLUMN another_name TO {name}")
        told = {*recipes.names_it((table, name)), *who_asked({(table, name)})}
        stopped, said, both = stopped + len(real), said + len(told), both + len(real & told)
    return (f"{len(columns)} columns got another name, one after the other. {stopped} times, a table or a question stopped.\n"
            f"The recipes had named {both} of them beforehand, and {said - both} that did not stop.")


def values(database) -> str:
    """Put other things into each column, make every table that comes after it, and compare."""
    before, columns = build.content(database), recipes.columns_of()
    kinds = {(table, name): kind for table, name, kind in database.execute("SELECT table_name, column_name, data_type FROM duckdb_columns() WHERE NOT internal").fetchall()}
    different = said = both = tried = 0
    for table in columns:
        for name in columns[table]:
            change = CHANGED.get(kinds[table, name], "{0} * 2 + 1").format(name)
            database.execute("BEGIN")
            database.execute(f"CREATE OR REPLACE TABLE {table} AS SELECT * REPLACE ({change} AS {name}) FROM {table}")
            plan = recipes.order()
            for other in plan[plan.index(table) + 1 if table in plan else 0:]:
                database.execute(f"CREATE OR REPLACE TABLE {other} AS {(recipes.TABLES / f'{other}.sql').read_text(encoding='utf-8')}")
            real = {column for column, number in build.content(database).items() if number != before[column]} - {(table, name)}
            database.execute("ROLLBACK")
            told = recipes.touched((table, name), rows_too=True)
            tried, different, said, both = tried + 1, different + len(real), said + len(told), both + len(real & told)
    return (f"{tried} columns got something else into them, one after the other. {different} times, another column came out different.\n"
            f"The recipes had named {both} of them beforehand, and {said - both} that stayed as they were.")


if __name__ == "__main__":
    with duckdb.connect() as everything:
        build.load(everything)
        build.make(everything)
        print({"names": names, "values": values}[sys.argv[1]](everything))
