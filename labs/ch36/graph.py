"""Read in each file of models/ what its table needs, and work out the order from that.

    python graph.py needs                    what each table needs
    python graph.py order                    an order in which nothing comes too early
    python graph.py make                     make the tables in that order
    python graph.py above app_page           everything that it is made from
    python graph.py below newest_trades      everything that is made from it
"""

import argparse
import re
import sys
from graphlib import CycleError, TopologicalSorter
from pathlib import Path

import duckdb

OWN = re.compile(r"\{\{ ref\('(\w+)'\) \}\}")               # a table that we make ourselves
GIVEN = re.compile(r"\{\{ source\('\w+', '(\w+)'\) \}\}")   # a table that is in the store already
ONLY_FOR_DBT = re.compile(r"\{\{ config\(.*?\) \}\}|\{% if .*?endif %\}", re.DOTALL)   # from section 36.7 on


def read(folder: str) -> dict[str, str]:
    """Return the query of each table."""
    return {file.stem: file.read_text(encoding="utf-8") for file in sorted(Path(folder).glob("*.sql"))}


def graph_of(queries: dict[str, str]) -> dict[str, list[str]]:
    """Return for each table the tables that it needs."""
    return {name: sorted(set(OWN.findall(query))) for name, query in queries.items()}


def above(name: str, graph: dict[str, list[str]]) -> set[str]:
    """Return everything that a table is made from, however far up."""
    return {name for needed in graph[name] for name in {needed, *above(needed, graph)}}


def below(name: str, graph: dict[str, list[str]]) -> set[str]:
    """Return everything that is made from a table, however far down."""
    return {other for other in graph if name in above(other, graph)}


def with_names(query: str) -> str:
    """Return a query with the names of the tables where the file says ref and source."""
    return GIVEN.sub(r"\1", OWN.sub(r"\1", ONLY_FOR_DBT.sub("", query)))


def make(queries: dict[str, str], order: list[str], place: str) -> None:
    """Make the tables, one after the other."""
    with duckdb.connect(place) as store:
        for name in order:
            store.execute(f"CREATE OR REPLACE TABLE {name} AS\n{with_names(queries[name])}")
            print(f"{name:<14}{store.execute(f'SELECT count(*) FROM {name}').fetchone()[0]:>4} rows")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("what", choices=["needs", "order", "make", "above", "below"])
    parser.add_argument("table", nargs="?")
    parser.add_argument("--models", default="models", help="another folder than models")
    parser.add_argument("--in", dest="place", default="store.duckdb", help="another store than store.duckdb")
    options = parser.parse_args()
    queries = read(options.models)
    graph = graph_of(queries)
    try:
        order = list(TopologicalSorter(graph).static_order())
    except CycleError as problem:
        first, *others = reversed(problem.args[1])
        print(f"REFUSED: a circle. {first} needs {', which needs '.join(others)}")
        return 1
    if options.what == "needs":
        for name, needed in graph.items():
            print(f"{name:<14}needs {', '.join(needed) or 'nothing of ours'}")
    elif options.what == "order":
        print(*order, sep="\n")
    elif options.what == "make":
        make(queries, order, options.place)
    else:
        found = (above if options.what == "above" else below)(options.table, graph)
        print(*(name for name in order if name in found), sep="\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
