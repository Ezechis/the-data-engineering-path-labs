"""Keep what our trades looked like on every evening, so that a month can be printed again as it was.

    python src/lake.py keep 2027-02-16      write down what has changed since the last time, as one version
    python src/lake.py close 2027-01        give the newest version the name of a month
    python src/lake.py month 2027-01        the month as it was when it was closed, and what was put right since
    python src/lake.py clean                write small papers together, and let versions without a name go

work/ shows only today, and it can be made again. lake/ shows every evening that was kept, and it cannot be made again.
docs/the-lake.md says what is in it, and what never gets in.
"""

import argparse
import calendar
import sys
from collections.abc import Iterator
from contextlib import contextmanager
from datetime import date, timedelta
from pathlib import Path

import duckdb

DATABASE = Path("work/markets.duckdb")
LAKE = Path("lake")
REGISTER = "register.ducklake"
LAST = 30                                   # so many versions stay, with a name or without
COLUMNS = "trade_id, day, branch, client_no, symbol, side, quantity, naira, commission_ngn"
SIGN = "SELECT count(*), sum(hash(COLUMNS(*))) FROM trades"
Connection = duckdb.DuckDBPyConnection


@contextmanager
def open_lake(folder: Path = LAKE) -> Iterator[Connection]:
    """Open the register, and close it again. DuckDB fetches the part that it needs once, from the internet."""
    folder.mkdir(exist_ok=True)
    with duckdb.connect() as lake:
        lake.execute("INSTALL ducklake")
        lake.execute(f"ATTACH 'ducklake:{(folder / REGISTER).as_posix()}' AS lake (DATA_PATH '{(folder / 'files').as_posix()}', DATA_INLINING_ROW_LIMIT 0)")
        lake.execute("USE lake")
        yield lake


@contextmanager
def one_version(lake: Connection, why: str) -> Iterator[None]:
    """Everything inside becomes one version, or nothing does."""
    lake.execute("BEGIN")
    try:
        yield
        lake.execute("CALL lake.set_commit_message('src/lake.py', ?)", [why])
        lake.execute("COMMIT")
    except BaseException:
        lake.execute("ROLLBACK")
        raise


def versions(lake: Connection) -> list[int]:
    """Return the numbers of all versions that are still there."""
    return [number for (number,) in lake.execute("SELECT snapshot_id FROM lake.snapshots() ORDER BY 1").fetchall()]


def closed(lake: Connection) -> dict[str, int]:
    """Return {month: its version}."""
    return dict(lake.execute("FROM month_ends ORDER BY month").fetchall())


def keep(lake: Connection, evening: date, database: Path = DATABASE) -> str:
    """Bring the difference between today's trades and the last version. If there is none, there is no new version."""
    lake.execute(f"ATTACH '{database.as_posix()}' AS work (READ_ONLY)")
    if len(versions(lake)) == 1:                                            # the empty register
        with one_version(lake, "The tables"):
            lake.execute(f"CREATE TABLE trades AS SELECT {COLUMNS} FROM work.wide_trades LIMIT 0")
            lake.execute("CREATE TABLE month_ends (month VARCHAR, version INTEGER)")
            lake.execute("CREATE TABLE evenings (evening DATE, version INTEGER)")
    now = f"SELECT {COLUMNS} FROM work.wide_trades"
    [(new,)] = lake.execute(f"SELECT count(*) FROM ({now} EXCEPT FROM trades)").fetchall()
    [(old,)] = lake.execute(f"SELECT count(*) FROM (FROM trades EXCEPT {now})").fetchall()
    if not new and not old:
        return f"{evening}: nothing is different from version {versions(lake)[-1]}"
    with one_version(lake, f"Evening of {evening}"):
        lake.execute(f"DELETE FROM trades WHERE trade_id IN (SELECT trade_id FROM (FROM trades EXCEPT {now}))")
        lake.execute(f"INSERT INTO trades ({now} EXCEPT FROM trades)")
        lake.execute("INSERT INTO evenings VALUES (?, ?)", [evening, versions(lake)[-1] + 1])
    return f"{evening}: version {versions(lake)[-1]}, {new} rows brought, {old} struck out"


def last_weekday(month: date) -> date:
    """Return the last day of a month that is not a Saturday or a Sunday."""
    day = month.replace(day=calendar.monthrange(month.year, month.month)[1])
    return day - timedelta(days=max(0, day.weekday() - 4))


def close(lake: Connection, month: str) -> str:
    """Give the newest evening the name of a month that is over. A name is given once."""
    [(evening, version)] = lake.execute("SELECT max(evening), max(version) FROM evenings").fetchall()
    if month in closed(lake):
        raise ValueError(f"{month} was closed already. It is version {closed(lake)[month]}")
    if evening < last_weekday(date.fromisoformat(f"{month}-01")):
        raise ValueError(f"{month} is not over. The last evening that was kept is {evening}")
    with one_version(lake, f"{month} is closed"):
        lake.execute("INSERT INTO month_ends VALUES (?, ?)", [month, version])
    return f"{month} is closed: it is version {version}, the evening of {evening}"


def month_page(lake: Connection, month: str) -> str:
    """Return the month as it was when it was closed, today's beside it, and every trade that is different."""
    if month not in closed(lake):
        raise ValueError(f"{month} was never closed, so nobody can say what it looked like")
    of_month = f"SELECT {COLUMNS} FROM trades {{}} WHERE strftime(day, '%Y-%m') = '{month}'"
    then, now = of_month.format(f"AT (VERSION => {closed(lake)[month]})"), of_month.format("")
    rows = lake.execute(f"""
        SELECT coalesce(branch, 'all'), sum(old), sum(naira_then), sum(new), sum(naira_now)
        FROM (SELECT branch, 1 AS old, naira AS naira_then, 0 AS new, 0 AS naira_now FROM ({then}) UNION ALL SELECT branch, 0, 0, 1, naira FROM ({now}))
        GROUP BY ROLLUP (branch) ORDER BY branch IS NULL, branch""").fetchall()
    changed = lake.execute(f"""
        SELECT trade_id, 'struck out' AS what, day, branch, naira FROM ({then} EXCEPT {now})
        UNION ALL SELECT trade_id, 'today', day, branch, naira FROM ({now} EXCEPT {then}) ORDER BY trade_id, what""").fetchall()
    lines = [f"{month}, version {closed(lake)[month]}", f"{'':<16}{'when it was closed':>30}{'today':>30}"]
    lines += [f"{branch:<16}{old:>8}{naira_then:>22,.2f}{new:>8}{naira_now:>22,.2f}" for branch, old, naira_then, new, naira_now in rows]
    lines += [f"put right since: {len({trade for trade, *_ in changed})}"]
    lines += [f"  {trade}  {what:<11}{day}  {branch:<16}{naira:>16,.2f}" for trade, what, day, branch, naira in changed]
    return "\n".join(lines)


def signs(lake: Connection) -> dict[str, tuple | None]:
    """Return a short sign for the trades as they are today, and at the end of each month."""
    then = {month: lake.execute(f"{SIGN} AT (VERSION => {version})").fetchone() for month, version in closed(lake).items()}
    return {"today": lake.execute(SIGN).fetchone()} | then


def clean(lake: Connection, last: int = LAST) -> str:
    """Write the small papers together, and let go of old versions without a name. First compare, and only then throw away."""
    before = signs(lake)
    lake.execute("CALL ducklake_rewrite_data_files('lake', delete_threshold => 0)")
    lake.execute("CALL ducklake_merge_adjacent_files('lake')")
    there = versions(lake)
    go = [number for number in there[:-last] if number not in closed(lake).values()]
    if go:
        lake.execute(f"CALL ducklake_expire_snapshots('lake', versions => {go})")
    if signs(lake) != before:
        raise ValueError("a number has changed, so nothing was thrown away. Fetch the second copy, and ask why")
    lake.execute("CALL ducklake_cleanup_old_files('lake', cleanup_all => true)")
    lake.execute("CALL ducklake_delete_orphaned_files('lake', cleanup_all => true)")
    if signs(lake) != before:
        raise ValueError("a paper is missing that was needed. Fetch the second copy")
    return f"{len(go)} versions let go, {len(there) - len(go)} kept. Today and {len(before) - 1} closed months: every number as before"


def main(words: list[str] | None = None) -> int:
    """Do what was asked, and return the exit code."""
    parser = argparse.ArgumentParser(prog="lake")
    parser.add_argument("--lake", type=Path, default=LAKE, help="another folder, to try something")
    asked = parser.add_subparsers(dest="asked", required=True)
    keeping = asked.add_parser("keep")
    keeping.add_argument("evening", type=date.fromisoformat, help="such as 2027-02-16")
    keeping.add_argument("--from", dest="database", type=Path, default=DATABASE)
    for name in ("close", "month"):
        asked.add_parser(name).add_argument("month", help="such as 2027-01")
    asked.add_parser("clean")
    options = parser.parse_args(words)
    try:
        with open_lake(options.lake) as lake:
            if options.asked == "keep":
                print(keep(lake, options.evening, options.database))
            elif options.asked == "clean":
                print(clean(lake))
            else:
                print({"close": close, "month": month_page}[options.asked](lake, options.month))
    except (ValueError, duckdb.Error) as problem:
        print(f"REFUSED: {str(problem).splitlines()[0]}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
