"""Do one night's work: take in what the office has answered up to one evening, and make again what that touches.

    python src/night.py 2027-01-12 --in work/new.duckdb

An answer that is in already is not taken a second time, so you may run this as often as you like, for any evening.
It works on a copy. night.sh gives the copy its name when everything is done, and nobody sees it before.

The files in star/ say how they want to be made. If the first lines have "-- slice: day", only the days that were
touched are made again. All the other tables are small, and they are made anew.
"""

import argparse
import re
import sys
from datetime import UTC, date, datetime
from pathlib import Path

import agree
import duckdb
import land
import materialize
import play

ANSWER = "work/answer.parquet"
LINE = Path("work/this_run.csv")

SAME_TRADE = "a.trade_date = t.trade_date AND a.side = t.side AND a.quantity = t.quantity AND a.price_ngn = t.price_ngn"
NEW = f"SELECT trade_id, trade_date FROM '{ANSWER}' WHERE trade_id NOT IN (SELECT trade_id FROM trades)"
CHANGED = f"""
    SELECT t.trade_id, t.trade_date, a.trade_date FROM trades AS t JOIN '{ANSWER}' AS a USING (trade_id)
    WHERE NOT ({SAME_TRADE})
       OR coalesce(a.branch_code, '') <> coalesce((SELECT branch_code FROM trade_branch WHERE trade_id = t.trade_id), '')"""
MOVED = f"""
    SELECT t.trade_id FROM trades AS t JOIN '{ANSWER}' AS a USING (trade_id)
    WHERE a.client_no <> t.client_no OR a.symbol <> t.symbol ORDER BY 1"""
GONE = f"SELECT trade_id, trade_date FROM trades WHERE trade_id NOT IN (SELECT trade_id FROM '{ANSWER}')"
PUT_IN = (
    f"""UPDATE trades AS t SET trade_date = a.trade_date, side = a.side, quantity = a.quantity, price_ngn = a.price_ngn
        FROM '{ANSWER}' AS a WHERE a.trade_id = t.trade_id AND NOT ({SAME_TRADE})""",
    f"""INSERT INTO trades SELECT trade_id, trade_date, client_no, symbol, side, quantity, price_ngn FROM '{ANSWER}'
        WHERE trade_id NOT IN (SELECT trade_id FROM trades)""",
    f"DELETE FROM trade_branch WHERE trade_id IN (SELECT trade_id FROM '{ANSWER}')",
    f"INSERT INTO trade_branch SELECT trade_id, branch_code FROM '{ANSWER}' WHERE branch_code IS NOT NULL")


def put_in(database, seen: dict[str, set]) -> None:
    """Put the rows of one answer in, and remember which trades and which days it has touched."""
    moved = database.execute(MOVED).fetchall()
    if moved:
        raise ValueError(f"{moved[0][0]} has another client or another share now. Make everything again: bash make_db.sh")
    for name, question in (("new", NEW), ("changed", CHANGED)):
        for number, *days in database.execute(question).fetchall():
            seen[name].add(number)
            seen["days"].update(days)
    for statement in PUT_IN:
        database.execute(statement)


def take_out(database, file: str, seen: dict[str, set]) -> None:
    """Take out what is not on a list of every trade."""
    gone = database.execute(GONE).fetchall()
    if len(gone) > play.MOST_GONE:
        raise ValueError(f"{file} would take out {len(gone)} trades. Look at it first")
    for number, day in gone:
        seen["gone"].add(number)
        seen["days"].add(day)
        for table in ("trade_branch", "trades"):
            database.execute(f"DELETE FROM {table} WHERE trade_id = $1", [number])


def take_in(database, evening: date) -> dict[str, set]:
    """Take in every answer up to this evening that is not in yet, the oldest first. Return what that touched."""
    seen = {name: set() for name in ("answers", "new", "changed", "gone", "days")}
    named = set()
    already = {file for file, in database.execute("SELECT file FROM answers_in").fetchall()}
    good = {line["file"] for line in play.answers(*play.SOURCES)}
    for line in land.register():
        if line["source"] not in play.SOURCES or line["file"] in already or line["day"] > evening.isoformat():
            continue
        database.execute("INSERT INTO answers_in VALUES ($1)", [line["file"]])
        if line["file"] not in good:                    # somebody has set it aside
            continue
        if agree.main(f"agreements/{line['source']}.json", line["file"], ANSWER):
            raise ValueError(f"{line['file']} is not as agreed")
        if line["source"] == "office_trades":
            put_in(database, seen)
        if play.names_every_trade(line):
            take_out(database, line["file"], seen)
            named = play.numbers(database, f"'{ANSWER}'")
        seen["answers"].add(line["file"])
    missing = sorted(named - play.numbers(database, "trades"))
    if missing:
        raise ValueError(f"the office has {', '.join(missing)}, and no answer has brought them. Ask for everything")
    return seen


def make_again(database, days: list[date]) -> None:
    """Make the tables of the star again: the large ones only for these days."""
    for file in materialize.the_star():
        text = file.read_text(encoding="utf-8")
        wanted = materialize.read(text)
        if re.search(r"^-- slice: day$", text, re.MULTILINE):
            database.execute(f"DELETE FROM {wanted.table} WHERE list_contains($days, day)", {"days": days})
            database.execute(f"INSERT INTO {wanted.table} SELECT * FROM (\n{text}\n) WHERE list_contains($days, day)",
                             {"days": days})
        else:
            database.execute(f"CREATE OR REPLACE TABLE {wanted.table} AS\n{text}")
        found = materialize.faults(database, wanted)
        if found:
            raise ValueError(f"{wanted.table}: {found[0]}")


def write_line(database, evening: date, seen: dict[str, set]) -> None:
    """Write the line for the book of the runs. night.sh puts it into the book when the new database has its name."""
    trades, naira = database.execute("SELECT count(*), sum(naira) FROM fact_trades").fetchone()
    counts = [len(seen[name]) for name in ("answers", "new", "changed", "gone")]
    made = " ".join(str(day) for day in sorted(seen["days"]))
    line = [evening, f"{datetime.now(UTC):%Y-%m-%d %H:%M:%S}", *counts, made, trades, naira]
    LINE.write_text(",".join(map(str, line)) + "\n", encoding="utf-8", newline="\n")


def main(words: list[str] | None = None) -> int:
    """Do the night's work, and say what was done."""
    parser = argparse.ArgumentParser(prog="night")
    parser.add_argument("evening", type=date.fromisoformat, help="such as 2027-01-12")
    parser.add_argument("--in", dest="place", required=True, help="the copy to work on")
    options = parser.parse_args(words)
    with duckdb.connect(options.place) as database:
        try:
            seen = take_in(database, options.evening)
            if seen["days"]:
                make_again(database, sorted(seen["days"]))
        except (ValueError, duckdb.Error) as problem:
            print(f"REFUSED: {str(problem).splitlines()[0]}", file=sys.stderr)
            return 1
        write_line(database, options.evening, seen)
    print(f"{options.evening}: {len(seen['answers'])} answers, {len(seen['new'])} new trades, "
          f"{len(seen['changed'])} changed, {len(seen['gone'])} gone")
    print("made again:", " ".join(str(day) for day in sorted(seen["days"])) or "nothing")
    return 0


if __name__ == "__main__":
    sys.exit(main())
