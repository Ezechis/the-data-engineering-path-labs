"""Read the recipes in tables/, and say which column goes where. Nothing is run here: it is all in the SQL."""

from dataclasses import dataclass
from functools import cache
from graphlib import TopologicalSorter
from pathlib import Path

import sqlglot
from sqlglot import exp
from sqlglot.errors import OptimizeError
from sqlglot.optimizer.qualify import qualify
from sqlglot.optimizer.scope import Scope, build_scope, traverse_scope

Column = tuple[str, str]                         # a table, and a column in it
TABLES, LISTS = Path("tables"), Path("in")


@dataclass(frozen=True)
class Recipe:
    """What one table is made of."""

    values: dict[str, frozenset[Column]]         # each column, and the columns that its value is made of
    rows: frozenset[Column]                      # the columns that decide which rows there are


def origins(expression: exp.Expression, scope: Scope) -> set[Column]:
    """Follow every column in a piece of SQL to the table that it comes from."""
    found = set()
    for column in expression.find_all(exp.Column):
        source = scope.sources[column.table] if column.table else scope        # ORDER BY may use a name from the same SELECT
        if isinstance(source, exp.Table):
            found.add((source.name, column.name))
        else:                                    # it comes from a WITH, so go on from there
            inside = next(piece for piece in source.expression.selects if piece.alias_or_name == column.name)
            found |= origins(inside, source)
    return found


def read(sql: str, known: dict[str, list[str]]) -> Recipe:
    """Take one question apart. `known` has the columns of the tables that it may ask."""
    schema = {table: dict.fromkeys(columns, "VARCHAR") for table, columns in known.items()}
    tree = qualify(sqlglot.parse_one(sql, dialect="duckdb"), schema=schema, dialect="duckdb")
    top = build_scope(tree)
    values = {piece.alias_or_name: frozenset(origins(piece, top)) for piece in top.expression.selects}
    rows = set()
    for scope in traverse_scope(tree):
        for part in ("where", "group", "having", "order"):
            if clause := scope.expression.args.get(part):
                rows |= origins(clause, scope)
        for join in scope.expression.args.get("joins") or []:
            rows |= origins(join.args["on"], scope) if join.args.get("on") else set()
    return Recipe(values, frozenset(rows))


def asks(sql: str) -> set[str]:
    """Return the names of the tables in a piece of SQL, without those that it makes for itself."""
    tree = sqlglot.parse_one(sql, dialect="duckdb")
    return {table.name for table in tree.find_all(exp.Table)} - {cte.alias for cte in tree.find_all(exp.CTE)}


def lists() -> dict[str, list[str]]:
    """Return the lists that come from outside, with their headings."""
    return {path.stem: path.open(encoding="utf-8").readline().strip().split(",") for path in sorted(LISTS.glob("*.csv"))}


def order(folder: Path = TABLES) -> list[str]:
    """Return the tables in an order in which they can be made."""
    needs = {path.stem: asks(path.read_text(encoding="utf-8")) for path in sorted(folder.glob("*.sql"))}
    plan = TopologicalSorter({table: sorted(needed & needs.keys()) for table, needed in needs.items()})
    return list(plan.static_order())


@cache
def all_recipes(folder: Path = TABLES) -> dict[str, Recipe]:
    """Read every table in the folder, one after the other."""
    known, found = lists(), {}
    for table in order(folder):
        found[table] = read((folder / f"{table}.sql").read_text(encoding="utf-8"), known)
        known[table] = list(found[table].values)
    return found


def columns_of(folder: Path = TABLES) -> dict[str, list[str]]:
    """Return every table and every list, with its columns."""
    return lists() | {table: list(recipe.values) for table, recipe in all_recipes(folder).items()}


def next_ones(column: Column) -> list[Column]:
    """Return the columns whose value is made of this one, one step further."""
    return [(table, name) for table, recipe in all_recipes().items() for name, made_of in recipe.values.items() if column in made_of]


def touched(column: Column, rows_too: bool = False) -> set[Column]:
    """Return everything that hangs on this column, down to the end."""
    found, waiting = set(), [column]
    while waiting:
        here = waiting.pop()
        further = set(next_ones(here))
        if rows_too:                             # if other rows come through, every column of that table is another one
            further |= {(table, name) for table, recipe in all_recipes().items() if here in recipe.rows for name in recipe.values}
        waiting += further - found
        found |= further
    return found


def names_it(column: Column) -> list[str]:
    """Return the tables whose SQL has this column in it. They stop when it gets another name."""
    return [table for table, recipe in all_recipes().items() if column in recipe.rows.union(*recipe.values.values())]


@cache
def can_answer(sql: str) -> Recipe | None:
    """Read somebody else's question. If it asks for something that is not there, return nothing."""
    try:
        return read(sql, columns_of())
    except OptimizeError:
        return None
