"""Look at a wide table of your own: does it say the same as the star, trade by trade?

    python yours.py mine/my_wide.sql              it asks work/markets.duckdb, or year.duckdb if there is no such file
    python yours.py mine/my_wide.sql DATABASE     or the database that you name

Your file has the same first lines as the files in star/, and one row in it is one trade. It needs trade_id, naira and
at least four of the words that the star knows, under the same names. At the end everything is taken back.
"""

import sys
from pathlib import Path

import duckdb
from materialize import faults, read

STAR = """
    SELECT f.trade_id, f.day, d.month, d.month_name, d.weekday, b.branch, c.client_no, c.client, c.city, c.risk_profile,
           s.symbol, s.company, s.sector, f.side, f.quantity, f.naira, f.commission_ngn
    FROM fact_trades AS f
    JOIN dim_day AS d ON d.day = f.day
    JOIN dim_branch AS b ON b.branch_key = f.branch_key
    JOIN dim_client AS c ON c.client_key = f.client_key
    JOIN dim_security AS s ON s.security_key = f.security_key"""
NUMBERS = {"trade_id", "quantity", "naira", "commission_ngn"}


def fault(text: str, database) -> str:
    """Return the first thing that is not right yet, or nothing. The database stays as it was."""
    database.execute("BEGIN")
    try:
        wanted = read(text)
        database.execute(f"CREATE OR REPLACE TABLE {wanted.table} AS\n{wanted.query}")
        found = faults(database, wanted)
        if found:
            return f"{wanted.table}: {found[0]}."
        known = [column[0] for column in database.execute(f"SELECT * FROM ({STAR}) LIMIT 0").description]
        have = {column[0] for column in database.execute(f"SELECT * FROM {wanted.table} LIMIT 0").description}
        if not {"trade_id", "naira"} <= have:
            return "It needs a column trade_id and a column naira."
        words = [column for column in known if column in have and column not in NUMBERS]
        if len(words) < 4:
            return f"It has {len(words)} of the words that the star knows. Give it four at least."
        for column in (column for column in known if column in have):
            wrong = database.execute(f"""
                SELECT coalesce(s.trade_id, w.trade_id), s.{column}, w.{column}
                FROM ({STAR}) AS s FULL JOIN {wanted.table} AS w ON w.trade_id = s.trade_id
                WHERE s.{column} IS DISTINCT FROM w.{column} ORDER BY ALL""").fetchall()
            if wrong:
                trade, theirs, yours = wrong[0]
                return (f"{column} is different in {len(wrong)} trades. "
                        f"The first is {trade}: the star says {theirs}, and your table says {yours}.")
        return ""
    except (duckdb.Error, ValueError) as problem:
        return str(problem).splitlines()[0]
    finally:
        database.execute("ROLLBACK")


def main(file: str, database: str = "") -> int:
    """Say whether the table agrees with the star. The exit code is 1 if it does not."""
    path = Path(file).expanduser()
    project = Path("work/markets.duckdb")
    opened = Path(database) if database else project if project.is_file() else Path("year.duckdb")
    for needed in (path, opened):
        if not needed.is_file():
            print(f"There is no file {needed}")
            return 1
    with duckdb.connect(str(opened)) as connection:
        found = fault(path.read_text(encoding="utf-8"), connection)
    print(f"{path.name}: NOT YET. {found}" if found else f"{path.name} says the same as the star, for every trade")
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:]) if len(sys.argv) in (2, 3) else __doc__)
