"""Make the sales page for the days that you name. You may do it as often as you like.

    python day.py 2027-01-14                       one day
    python day.py 2027-01-12 2027-01-13            two days
    python day.py missing 2027-01-14               every day up to this one that has no line in the book of the runs

What a day has on the page is taken out, and what the office says about that day is put in. Both happen, or neither.
The clock is asked only for the book of the runs.

For the lab, --dark makes the light go out in the middle: after the old rows are gone, and before the new ones are in.
"""

import argparse
import os
import sys
from datetime import date
from pathlib import Path

import duckdb

FIRST_DAY = date(2027, 1, 4)
TABLES = """
    CREATE TABLE IF NOT EXISTS sales (day DATE, branch VARCHAR, symbol VARCHAR, trades INTEGER, naira DECIMAL(18,2));
    CREATE TABLE IF NOT EXISTS runs (
        run INTEGER PRIMARY KEY, day DATE NOT NULL, done_at TIMESTAMP NOT NULL,
        trades INTEGER NOT NULL, naira DECIMAL(18,2) NOT NULL, fingerprint VARCHAR NOT NULL)"""
FINGERPRINT = """
    SELECT coalesce(sum(trades), 0)::INTEGER, coalesce(sum(naira), 0)::DECIMAL(18,2),
           left(md5(coalesce(string_agg(concat_ws(' ', branch, symbol, trades, naira), ';' ORDER BY branch, symbol), '')), 8)
    FROM sales WHERE day = $day"""
WRITE_DOWN = """
    INSERT INTO runs SELECT (SELECT coalesce(max(run), 0) + 1 FROM runs), $day, (SELECT now FROM office.clock), $trades,
                            $naira, $fingerprint"""
MISSING = """
    SELECT d.day::DATE FROM generate_series($first::DATE, $last::DATE, INTERVAL 1 DAY) AS d (day)
    WHERE d.day::DATE NOT IN (SELECT day FROM runs) ORDER BY 1"""


def make(page, day: date, dark: bool = False) -> str:
    """Make one day of the page, and write it into the book. Return what the book now says."""
    page.execute("BEGIN")
    page.execute("DELETE FROM sales WHERE day = $day", {"day": day})
    if dark:
        print(f"{day}: the old rows are gone, and the light goes out", flush=True)
        os._exit(1)                                     # nobody has time to tidy up
    page.execute(f"INSERT INTO sales {Path('page.sql').read_text(encoding='utf-8')}", {"day": day})
    trades, naira, fingerprint = page.execute(FINGERPRINT, {"day": day}).fetchone()
    page.execute(WRITE_DOWN, {"day": day, "trades": trades, "naira": naira, "fingerprint": fingerprint})
    page.execute("COMMIT")
    return f"{day}: {trades:>2} trades, {naira:>13,.2f} naira, {fingerprint}"


def main(words: list[str] | None = None) -> int:
    """Make each day that was asked for."""
    parser = argparse.ArgumentParser(prog="day")
    parser.add_argument("days", nargs="+", metavar="DAY", help="such as 2027-01-14, or the word missing and a last day")
    parser.add_argument("--dark", action="store_true", help=argparse.SUPPRESS)
    options = parser.parse_args(words)
    with duckdb.connect("page.duckdb") as page:
        page.execute("ATTACH 'office.duckdb' AS office (READ_ONLY)")
        page.execute(TABLES)
        if options.days[0] == "missing":
            last = date.fromisoformat(options.days[1])
            days = [day for day, in page.execute(MISSING, {"first": FIRST_DAY, "last": last}).fetchall()]
        else:
            days = [date.fromisoformat(day) for day in options.days]
        for day in days:
            print(make(page, day, options.dark))
    if not days:
        print("no day is missing")
    return 0


if __name__ == "__main__":
    sys.exit(main())
