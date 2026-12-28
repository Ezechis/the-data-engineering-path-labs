"""Ask the same four questions of four models, and look whether they say the same.

    python compare.py

Each number says how many tables the query has to put together. The queries are in the folder questions/.
"""

import re
import sys
from pathlib import Path

import duckdb

DATABASE = "year.duckdb"
QUESTIONS = Path("questions")
MODELS = ("tables", "star", "wide", "vault")


def tables_in(query: str) -> int:
    """Return how many different tables a query reads. The names that WITH gives do not count."""
    given = set(re.findall(r"(\w+) AS \(", query))
    return len(set(re.findall(r"\b(?:FROM|JOIN) (\w+)", query)) - given)


def answer(database, folder: Path, model: str) -> tuple[list[tuple] | None, str]:
    """Return the rows that a model answers with, and its query. A model without a query cannot say."""
    file = folder / f"{model}.sql"
    if not file.is_file():
        return None, ""
    query = file.read_text(encoding="utf-8")
    return database.execute(query).fetchall(), query


def main() -> int:
    """Print one line for each question."""
    print(f"{'':<34}" + "".join(f"{model:>9}" for model in MODELS))
    with duckdb.connect(DATABASE, read_only=True) as database:
        for folder in sorted(QUESTIONS.iterdir()):
            right, first = answer(database, folder, "tables")
            title = first.splitlines()[0].removeprefix("-- ")
            shown = []
            for model in MODELS:
                rows, query = answer(database, folder, model)
                shown.append("-" if rows is None else str(tables_in(query)) if rows == right else f"says {rows[0][0]}")
            print(f"{title:<34}" + "".join(f"{words:>9}" for words in shown))
    return 0


if __name__ == "__main__":
    sys.exit(main())
