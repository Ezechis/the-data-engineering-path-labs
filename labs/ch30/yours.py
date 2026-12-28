"""Look at a question sheet of your own: is everything decided, and is one row what you say it is?

    python yours.py mine/my_question.md              it asks work/markets.duckdb, or year.duckdb if there is no such file
    python yours.py mine/my_question.md DATABASE     or the database that you name

The sheet has the lines of question.md that are named below, and your query at the end, between ```sql and ```.
Nothing is changed: the database is opened for reading only.
"""

import re
import sys
from pathlib import Path

import duckdb
from one_row import count, repeats

LINES = ["Asked by", "What happened", "One row is", "Key", "Left out, and said so"]


def read_sheet(text: str) -> tuple[dict[str, str], str]:
    """Return what stands behind each name, and the query."""
    said = {name.strip(): words.strip() for name, words in re.findall(r"^- \*\*(.+?):\*\*(.*)$", text, re.MULTILINE)}
    query = re.search(r"^```sql\n(.+?)^```", text, re.MULTILINE | re.DOTALL)
    return said, query.group(1).strip().rstrip(";") if query else ""


def fault(text: str, database) -> str:
    """Return the first thing that is not right yet, or nothing."""
    said, query = read_sheet(text)
    for name in LINES:
        if not said.get(name):
            return f"The line \"{name}\" is not there, or nothing stands behind it."
    if not re.match(r"(SELECT|WITH|FROM)\b", re.sub(r"^\s*--.*\n", "", query), re.IGNORECASE):
        return "There is no query between ```sql and ```. It should begin with SELECT or WITH."
    key = said["Key"].strip("`. ")
    try:
        columns = [column[0] for column in database.execute(f"SELECT * FROM ({query}) LIMIT 0").description]
        unknown = [name.strip() for name in key.split(",") if name.strip() not in columns]
        if unknown:
            return f"The key names {', '.join(unknown)}, and the query has only {', '.join(columns)}."
        rows, _, blank = count(database, f"({query})", key)
        twice = repeats(database, f"({query})", key)
    except duckdb.Error as problem:
        return f"DuckDB cannot answer the query. {str(problem).splitlines()[0]}"
    if not rows:
        return "The query finds no rows."
    if blank:
        return f"It says that one row is {said['One row is'].rstrip('.')}, and {key} is blank in {blank} rows."
    if twice:
        *name, many = twice[0]
        return f"It says that one row is {said['One row is'].rstrip('.')}, and {' '.join(map(str, name))} is there {many} times."
    return ""


def main(file: str, database: str = "") -> int:
    """Say whether the sheet is complete. The exit code is 1 if it is not."""
    path, project = Path(file).expanduser(), Path("work/markets.duckdb")
    place = Path(database) if database else project if project.is_file() else Path("year.duckdb")
    for needed in (path, place):
        if not needed.is_file():
            print(f"There is no file {needed}")
            return 1
    with duckdb.connect(str(place), read_only=True) as opened:
        found = fault(path.read_text(encoding="utf-8"), opened)
    print(f"{path.name}: NOT YET. {found}" if found else f"{path.name}: everything is decided, and one row is what it says")
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:]) if len(sys.argv) in (2, 3) else __doc__)
