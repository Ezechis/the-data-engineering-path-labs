"""Ask the office for its trades, and keep the answer as it came.

    python src/take_in.py everything          every trade that the office has
    python src/take_in.py new                 what has a later stamp than the newest one that we have
    python src/take_in.py new --back 120      the same, but beginning 120 minutes earlier
    python src/take_in.py numbers             the number of every trade, and nothing else

Each answer goes into raw/ through land.py, and stays there. The mark is not written down anywhere else:
it is the newest stamp in what has been kept.
"""

import argparse
import csv
import io
import sys
from datetime import datetime, timedelta
from pathlib import Path

import duckdb
import land

OFFICE = Path.home() / "office" / "office.duckdb"      # the only line that is not as in the lab


def newest_stamp() -> datetime | None:
    """Return the mark: the newest stamp in all the answers that we have kept."""
    stamps = []
    for line in land.register():
        if line["source"] == "office_trades":
            with open(line["file"], encoding="utf-8", newline="") as file:
                stamps += [row["changed_at"] for row in csv.DictReader(file)]
    return datetime.fromisoformat(max(stamps)) if stamps else None


def ask(what: str, mark: datetime | None = None) -> tuple[bytes, int, datetime]:
    """Ask the office one question. Return the answer as CSV, its rows, and what the office's clock says."""
    question = f"SELECT {'trade_id' if what == 'numbers' else '*'} FROM trades"
    if mark:
        question += " WHERE changed_at > $mark"
    with duckdb.connect(OFFICE, read_only=True) as office:
        now = office.execute("SELECT now FROM clock").fetchone()[0]
        found = office.execute(question + " ORDER BY trade_id", {"mark": mark} if mark else None)
        names, rows = [column[0] for column in found.description], found.fetchall()
    text = io.StringIO()
    writer = csv.writer(text, lineterminator="\n")
    writer.writerows([names, *rows])
    return text.getvalue().encode(), len(rows), now


def main(words: list[str] | None = None) -> int:
    """Do what was asked, and say what came."""
    parser = argparse.ArgumentParser(prog="take_in")
    parser.add_argument("what", choices=["everything", "new", "numbers"])
    parser.add_argument("--back", type=int, default=0, help="how many minutes to look back")
    options = parser.parse_args(words)
    if not Path(OFFICE).exists():
        print(f"ERROR: there is no office at {OFFICE}. Make it first, with office.py", file=sys.stderr)
        return 1
    mark, name = None, options.what
    if options.what == "new":
        mark = newest_stamp()
        if mark is None:
            print("ERROR: there is nothing yet. Take in everything first", file=sys.stderr)
            return 1
        mark -= timedelta(minutes=options.back)
        name = f"after_{mark:%Y-%m-%d_%H-%M-%S}"        # the name says what was asked
    body, rows, now = ask(options.what, mark)
    source = "office_numbers" if options.what == "numbers" else "office_trades"
    place, _ = land.keep(body, source, now.date(), f"{name}.csv", now.date())
    print(f"{rows:>4} rows, {len(body):>6,} bytes  {place}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
