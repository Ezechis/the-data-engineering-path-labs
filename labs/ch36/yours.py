"""Put a table of your own among the others, make them all for two evenings, and see whether yours keeps its promises.

    python yours.py mine/month_page.sql

Your file makes the table month_page, with one row for each month and branch: month (its first day), branch, trades, naira.
The program works in a store of its own, and changes nothing of yours.
"""

import re
import sys
import tempfile
from datetime import date
from graphlib import TopologicalSorter
from pathlib import Path

import duckdb
import evening
import graph

HERE = Path(__file__).resolve().parent
WANTED = ["month", "branch", "trades", "naira"]
EVENINGS = [date(2027, 1, 15), date(2027, 1, 18)]
PLAIN = re.compile(r"\b(?:FROM|JOIN)\s+(\w+)", re.IGNORECASE)
RIGHT = """
    SELECT date_trunc('month', trade_date)::DATE AS month, count(*) AS trades, sum(quantity * price_ngn) AS naira
    FROM newest_trades GROUP BY 1"""


class NotYet(Exception):
    """Something is not right yet, and this says what."""


def look_at_the_words(query: str, tables: set[str]) -> None:
    """Does the file say what it needs, so that others can read it there?"""
    for name in PLAIN.findall(query):
        if name in tables:
            raise NotYet(f"It reads {name} by its name, so nobody can see that it needs it. Write {{{{ ref('{name}') }}}}")
    if not graph.OWN.search(query):
        raise NotYet("It has no ref, so it does not say which of our tables it needs.")


def look_at_the_table(store) -> None:
    """Is the table what it should be?"""
    columns = [column[0] for column in store.execute("FROM month_page LIMIT 0").description]
    if columns != WANTED:
        raise NotYet(f"Its columns are {', '.join(columns)}. Wanted: {', '.join(WANTED)}.")
    kind = store.execute("SELECT typeof(month) FROM month_page LIMIT 1").fetchone()
    if kind != ("DATE",):
        raise NotYet("month is no date. There are two Januaries in the store, and they are not the same month.")
    twice = store.execute("SELECT month, branch FROM month_page GROUP BY ALL HAVING count(*) > 1 ORDER BY ALL").fetchone()
    if twice:
        raise NotYet(f"{twice[0]:%B %Y} and {twice[1]} have more than one row.")
    if store.execute("SELECT count(*) FROM month_page WHERE branch IS NULL").fetchone()[0]:
        raise NotYet("Some rows have no branch. What about the trades that came by the app?")
    wrong = store.execute(f"""
        SELECT r.month, coalesce(m.trades, 0), r.trades
        FROM ({RIGHT}) AS r
        LEFT JOIN (SELECT month, sum(trades) AS trades, sum(naira) AS naira FROM month_page GROUP BY month) AS m USING (month)
        WHERE (m.trades, m.naira) IS DISTINCT FROM (r.trades, r.naira) ORDER BY 1""").fetchone()
    if wrong:
        raise NotYet(f"{wrong[0]:%B %Y} has {wrong[1]} trades on your page, and {wrong[2]} in the office's answers, or other naira.")


def main(file: str) -> int:
    """Say whether the table is one that others can build on. The exit code is 1 if it is not."""
    path = Path(file).expanduser()
    if not path.is_file():
        print(f"There is no file {path}")
        return 1
    queries = graph.read(str(HERE / "tables"))
    queries = {name: PLAIN.sub(lambda found: found[0].replace(found[1], f"{{{{ ref('{found[1]}') }}}}")
                               if found[1] in queries else found[0], text) for name, text in queries.items()}
    query = path.read_text(encoding="utf-8").strip().rstrip(";")
    try:
        look_at_the_words(query, set(queries))
        queries["month_page"] = query
        order = list(TopologicalSorter(graph.graph_of(queries)).static_order())
        with tempfile.TemporaryDirectory() as folder, duckdb.connect(f"{folder}/store.duckdb") as store:
            store.execute(evening.BEGIN)
            for day in EVENINGS:
                evening.put_in(store, day)
                for name in order:
                    store.execute(f"CREATE OR REPLACE TABLE {name} AS\n{graph.with_names(queries[name])}")
                look_at_the_table(store)
    except (NotYet, duckdb.Error, KeyError) as problem:
        print(f"{path.name}: NOT YET. {str(problem).splitlines()[0]}")
        return 1
    needed = ", ".join(graph.graph_of({"it": query})["it"])
    print(f"{path.name}: it needs {needed}, it comes at its place on both evenings, and no trade is lost")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]) if len(sys.argv) == 2 else __doc__)
