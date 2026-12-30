"""Say what every table is, what it is made of, and who gets something out of it.

    python src/whose.py whom rate_once.central      if this column changes, who has to know?
    python src/whose.py page                        write docs/catalogue.md again

It reads the files of this project and never the real database, so it can be asked at any time, and in the gate too.
What only a person can know stands in docs/tables.md (what one row is), docs/who-answers.csv and docs/who-reads.csv.
"""

import csv
import re
import sys
from collections import defaultdict
from collections.abc import Iterable, Iterator, Mapping
from dataclasses import dataclass
from functools import cached_property
from pathlib import Path

import duckdb
import share
import sqlglot
from sqlglot import exp
from sqlglot.optimizer.qualify import qualify
from sqlglot.optimizer.scope import traverse_scope

PROJECT = Path(__file__).resolve().parents[1]
PAGE = "docs/catalogue.md"
BY_A_PROGRAM = {"client_history": "src/history.py"}      # a table that no file in sql/ makes
Column = tuple[str, str]
Schema = Mapping[str, Mapping[str, str]]            # each table, with its columns and their types


def plain(model: str) -> str:
    """Return the SQL of a model as it is when the whole table is made: without what is meant for dbt."""
    model = re.sub(r"\A\{\{ config\(.*?(?=^(?:SELECT|WITH)\b)", "", model, flags=re.DOTALL | re.MULTILINE)
    model = re.sub(r"\{% if is_incremental\(\) %\}.*?\{% endif %\}", "", model, flags=re.DOTALL)
    return re.sub(r"\{\{ (?:ref|source)\((?:'\w+', )?'(\w+)'\) \}\}", r"\1", model)


@dataclass(frozen=True)
class Question:
    """Something that asks tables: a view, a model, a file for others, a report or a check."""

    name: str
    place: str
    sql: str
    makes_a_table: bool

    @cached_property
    def trees(self) -> list[exp.Query]:
        """Take the SQL apart."""
        return [tree for tree in sqlglot.parse(self.sql, dialect="duckdb") if isinstance(tree, exp.Query)]

    @cached_property
    def asks(self) -> set[str]:
        """Return the tables that it asks, without those that it makes for itself."""
        return {table.name for tree in self.trees for table in tree.find_all(exp.Table)} - {
            cte.alias for tree in self.trees for cte in tree.find_all(exp.CTE)}

    def names(self, schema: Schema) -> set[Column]:
        """Return every column that it names. If one of them gets another name, this question stops."""
        found = set()
        for tree in self.trees:
            whole = qualify(tree.copy(), schema=dict(schema), dialect="duckdb", validate_qualify_columns=False)
            for scope in traverse_scope(whole):
                for column in scope.columns:
                    if isinstance(source := scope.sources.get(column.table), exp.Table):
                        found.add((source.name, column.name))
        return found


class Project:
    """All tables of a project, and everything that asks them."""

    def __init__(self, folder: Path = PROJECT) -> None:
        self.folder = folder
        self.questions = list(self._questions())
        self.columns = self._columns()

    def _read(self, place: str) -> str:
        return (self.folder / place).read_text(encoding="utf-8")

    def _places(self, *patterns: str) -> list[str]:
        return [path.relative_to(self.folder).as_posix() for pattern in patterns for path in sorted(self.folder.glob(pattern))]

    def _makers(self) -> list[str]:
        """Return the files in sql/ that make tables, in the order of make_db.sh. The others fill them."""
        [names] = re.findall(r"sql/\{(.*?)\}\.sql", self._read("make_db.sh"))
        return [place for place in (f"sql/{name}.sql" for name in names.split(",")) if re.search(r"^CREATE ", self._read(place), re.MULTILINE)]

    def _questions(self) -> Iterator[Question]:
        for place in self._makers():
            for name, sql in re.findall(r"^CREATE VIEW (\w+) AS\n(.*?;)", self._read(place), re.DOTALL | re.MULTILINE):
                yield Question(name, place, sql, True)
        for place in self._places("models/*.sql"):
            yield Question(Path(place).stem, place, plain(self._read(place)), True)
        for name, (sql, _) in share.TABLES.items():
            yield Question(f"share/{name}.parquet", "src/share.py", sql, True)
        for place in self._places("reports/*.sql", "checks/**/*.sql"):
            yield Question(place, place, self._read(place), False)

    def _columns(self) -> Schema:
        """Make every table once, with nothing in it, and look which columns it has."""
        found: dict[str, dict[str, str]] = defaultdict(dict)
        with duckdb.connect() as empty:
            for place in self._makers():
                empty.execute(self._read(place))
            for name, place in BY_A_PROGRAM.items():
                [made] = re.findall(rf"CREATE OR REPLACE TABLE {name} [^\"]*", self._read(place))
                empty.execute(made)
            waiting = [question for question in self.questions if question.makes_a_table and question.place.startswith(("models/", "src/"))]
            while waiting:
                question = next(q for q in waiting if not q.asks & {other.name for other in waiting})
                empty.execute(f'CREATE TABLE "{question.name}" AS {question.sql}')
                waiting.remove(question)
            for table, name, kind in empty.execute("""SELECT table_name, column_name, data_type FROM duckdb_columns()
                                                      WHERE NOT internal ORDER BY table_name, column_index""").fetchall():
                found[table][name] = kind
        return dict(found)

    def after(self, table: str) -> list[str]:
        """Return every table that is made of this one, and of those, down to the end."""
        found: list[str] = []
        waiting = [table]
        while waiting:
            here = waiting.pop(0)
            further = [q.name for q in self.questions if q.makes_a_table and here in q.asks and q.name not in found]
            found += further
            waiting += further
        return found

    def naming(self, column: Column) -> list[Question]:
        """Return every question that has this column in it."""
        return [question for question in self.questions if column[0] in question.asks and column in question.names(self.columns)]

    def with_both_words(self, column: Column) -> list[str]:
        """Return the programs in which both names stand. SQL in a program is only text, so a person has to look."""
        makers = {*self._makers(), "src/share.py", "src/whose.py"}
        return [place for place in self._places("src/**/*.py", "sql/*.sql", "flow/*.py")
                if place not in makers and all(re.search(rf"\b{word}\b", self._read(place)) for word in column)]

    def readers(self) -> list[dict[str, str]]:
        """Return the people who get something, as docs/who-reads.csv has them."""
        with open(self.folder / "docs/who-reads.csv", encoding="utf-8", newline="") as file:
            return list(csv.DictReader(file))

    def answers_for(self) -> dict[str, str]:
        """Return who answers for each table."""
        with open(self.folder / "docs/who-answers.csv", encoding="utf-8", newline="") as file:
            return {row["table"]: row["who"] for row in csv.DictReader(file)}

    def one_row_is(self) -> dict[str, str]:
        """Return what one row of each table is, from the two pages where a person has written it."""
        pages = self._read("docs/tables.md") + self._read("docs/layout.md")
        return {name if "." not in name else f"share/{name}": words
                for name, words in re.findall(r"^\| `([\w.]+)` \| ([^|]+) \|", pages, re.MULTILINE)}

    def gaps(self) -> list[str]:
        """Return what a person still has to write down, and what they have written about something that is gone."""
        found = []
        known: dict[str, Iterable[str]] = {"docs/tables.md or docs/layout.md": self.one_row_is().keys(), "docs/who-answers.csv": self.answers_for().keys()}
        for place, described in known.items():
            found += [f"{table} is not in {place}" for table in self.columns if table not in described]
            found += [f"{table} is in {place}, and there is no such table" for table in described if table not in self.columns]
        return found + [f"{reader['who']} reads {reader['table']}, and there is no such table" for reader in self.readers()
                        if reader["table"] not in self.columns]


def whom(project: Project, column: Column) -> list[str]:
    """Return everybody who has to know if this column changes."""
    if column[1] not in project.columns.get(column[0], {}):
        raise ValueError(f"there is no column {'.'.join(column)}")
    named, places = project.naming(column), project.with_both_words(column)
    behind = {table: None for question in named if question.makes_a_table for table in [question.name, *project.after(question.name)]}
    people = [f"{reader['who']}: {reader['gets']}" for reader in project.readers() if reader["table"] in {column[0], *behind}]
    parts = {
        "If it gets another NAME, these stop at once:": [f"{q.name:<30}{q.place if q.place != q.name else ''}".rstrip() for q in named],
        "If it gets another MEANING, all of these go on, and may be wrong:": list(behind),
        "These people get something of it:": people,
        "These programs have both names in them. Look for yourself:": places,
    }
    return [line for title, lines in parts.items() for line in [title, *(f"    {line}" for line in lines or ["nobody that we know of"])]]


def page(project: Project) -> str:
    """Write one page about all tables."""
    rows, answers = project.one_row_is(), project.answers_for()
    lines = ["# Every table, and whose it is", "",
             "`python src/whose.py page` writes this page. Do not change it by hand: change the SQL, `docs/tables.md`,",
             "`docs/who-answers.csv` or `docs/who-reads.csv`, and let it be written again. A test looks whether that was done."]
    for table, columns in sorted(project.columns.items()):
        made_of = sorted({asked for q in project.questions if q.name == table for asked in q.asks})
        into = [q.name for q in project.questions if q.makes_a_table and table in q.asks]
        asked_by = [q.name for q in project.questions if not q.makes_a_table and table in q.asks]
        read_by = [f"{reader['who']} ({reader['gets']})" for reader in project.readers() if reader["table"] == table]
        lines += ["", f"## `{table}`", "", f"One row is {rows.get(table, 'something that nobody has written down')}. **{answers.get(table, 'Nobody')}** answers for it.", ""]
        for title, found in {"Made of": made_of, "Goes into": into, "Asked by": asked_by}.items():
            lines += [f"- {title}: {', '.join(f'`{name}`' for name in found)}"] if found else []
        lines += [f"- Read by: {'; '.join(read_by)}"] if read_by else []
        lines += [f"- Columns: {', '.join(f'`{name}` {kind}' for name, kind in columns.items())}"]
    return "\n".join(lines) + "\n"


def main(words: list[str]) -> int:
    """Answer, or write the page. The exit code is 1 if something has to be written down first."""
    project = Project()
    if words[:1] == ["whom"] and len(words) == 2:
        try:
            table, _, name = words[1].rpartition(".")
            print("\n".join(whom(project, (table, name))))
        except ValueError as problem:
            print(f"REFUSED: {problem}", file=sys.stderr)
            return 1
        return 0
    if words == ["page"]:
        (project.folder / PAGE).write_text(page(project), encoding="utf-8", newline="\n")
        gaps = project.gaps()
        print("\n".join([f"{PAGE}: {len(project.columns)} tables, {sum(map(len, project.columns.values()))} columns", *gaps]))
        return 1 if gaps else 0
    print(__doc__, file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
