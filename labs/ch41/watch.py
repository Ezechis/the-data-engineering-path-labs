"""Look at the firm, and say what a person has to know. Nothing else.

    python watch.py look "2027-02-04 14:30"        one look: everything that is not as it should be at that moment
    python watch.py play                           look every half hour from 3 to 15 February, and say each trouble once
    python watch.py morning "2027-02-10 08:00"     the page that lies on the desk that morning. Play first
    python watch.py play --dies "2027-02-08 10:00" the same, but the watch itself stops at that moment

What it looks for stands in checks/, one question in each file. The first lines of a file say what the trouble
is called, whether somebody has to be told now or in the morning, who minds, and which page says what to do.
"""

import argparse
import csv
import sys
from collections.abc import Iterator
from datetime import datetime, time, timedelta
from pathlib import Path
from typing import NamedTuple

import duckdb

DATABASE, SAID, LAST_LOOK = Path("month.duckdb"), Path("said.csv"), Path("last_look.txt")
FIRST, LAST = datetime(2027, 2, 3, 17), datetime(2027, 2, 15, 9, 20)       # the days that we play
EVERY = timedelta(minutes=30)
AWAKE = time(8), time(22)                                                  # the watch looks between these two
QUIET = timedelta(days=1)                                                  # not seen for this long: the trouble is over
HEADINGS = ["check", "name", "tell", "since", "last_seen", "looks", "what"]


class Check(NamedTuple):
    """One question, and what its first lines say about it."""

    name: str
    about: str
    tell: str
    who_minds: str
    page: str
    sql: str


class Trouble(NamedTuple):
    """One thing that is wrong, from the first look that found it to the last."""

    check: str
    name: str
    tell: str
    since: datetime
    last_seen: datetime
    looks: int
    what: str


def read_checks(folder: Path = Path("checks")) -> list[Check]:
    """Read the questions. A file that does not say whom to tell is a mistake, and stops us here."""
    checks = []
    for place in sorted(folder.glob("*.sql")):
        sql = place.read_text(encoding="utf-8")
        words = dict(line[3:].split(": ", 1) for line in sql.splitlines()[:4])
        checks.append(Check(place.stem, words["about"], words["tell"], words["who minds"], words["page"], sql))
    return checks


def ask(database: duckdb.DuckDBPyConnection, check: Check, now: datetime) -> list[tuple[str, str]]:
    """Ask one question as if it were that moment. If it cannot be asked, that is a trouble too."""
    try:
        return sorted(database.execute(check.sql, {"now": now}).fetchall())      # the same order every time
    except duckdb.Error as reason:
        return [("the watch", f"could not ask this question: {str(reason).splitlines()[0]}")]


def look(database: duckdb.DuckDBPyConnection, checks: list[Check], now: datetime) -> Iterator[tuple[Check, str, str]]:
    """Ask everything once."""
    for check in checks:
        for name, what in ask(database, check, now):
            yield check, name, what


def when(moment: datetime) -> str:
    """Return a moment as people write it."""
    return f"{moment:%a} {moment.day} {moment:%b, %H:%M}"


def message(check: Check, name: str, what: str, now: datetime) -> str:
    """Return what a person gets to read: what, since when, who minds, and where it says what to do."""
    return (f"{when(now)}. Tell {'somebody ' * (check.tell == 'now')}{check.tell}: {name}\n"
            f"    {check.about}.\n"
            f"    {what}.\n"
            f"    Who minds: {check.who_minds}.\n"
            f"    What to do: {check.page}")


def play(database: duckdb.DuckDBPyConnection, checks: list[Check], dies: datetime) -> tuple[list[Trouble], int, int]:
    """Look every half hour. Say a trouble when it is new, and not again while it lasts."""
    open_now: dict[tuple[str, str], Trouble] = {}
    over: list[Trouble] = []
    looks = found = 0
    now = FIRST
    while now <= min(LAST, dies):
        if AWAKE[0] <= now.time() <= AWAKE[1]:
            looks += 1
            for check, name, what in look(database, checks, now):
                found += 1
                key = check.name, name
                known = open_now.get(key)
                if known and now - known.last_seen > QUIET:                # it was over, and has come back
                    over.append(open_now.pop(key))
                    known = None
                if known:
                    open_now[key] = known._replace(last_seen=now, looks=known.looks + 1, what=what)
                    continue
                open_now[key] = Trouble(check.name, name, check.tell, now, now, 1, what)
                if check.tell == "now":
                    print(message(check, name, what, now) + "\n")
            LAST_LOOK.write_text(f"{now}\n", encoding="utf-8", newline="\n")
        now += EVERY
    return sorted([*over, *open_now.values()], key=lambda trouble: trouble.since), looks, found


def morning(now: datetime, checks: list[Check]) -> str:
    """Return the page for that morning. It comes every working day, also when nothing is on it."""
    about = {check.name: check for check in checks}
    with open(SAID, encoding="utf-8", newline="") as file:
        open_then = [line for line in csv.DictReader(file)
                     if datetime.fromisoformat(line["since"]) <= now
                     and now - datetime.fromisoformat(line["last_seen"]) <= QUIET]
    lines = [f"The page of {now:%A}, {now.day} {now:%B}. {len(open_then) or 'No'} trouble{'s' * (len(open_then) != 1)} open."]
    for line in open_then:
        check = about[line["check"]]
        since = datetime.fromisoformat(line["since"])
        lines += [f"  {line['name']}, since {when(since)}. {check.about}.", f"      {check.page}"]
    return "\n".join(lines)


def main(words: list[str] | None = None) -> int:
    """Do what was asked."""
    parser = argparse.ArgumentParser(prog="watch")
    parser.add_argument("what", choices=["look", "play", "morning"])
    parser.add_argument("moment", nargs="?", type=datetime.fromisoformat, default=LAST)
    parser.add_argument("--dies", type=datetime.fromisoformat, default=LAST)
    parser.add_argument("--checks", type=Path, default=Path("checks"), help="another folder with questions")
    options = parser.parse_args(words)
    checks = read_checks(options.checks)
    if options.what == "morning":
        print(morning(options.moment, checks))
        return 0
    with duckdb.connect(DATABASE, read_only=True) as database:
        if options.what == "look":
            found = list(look(database, checks, options.moment))
            for check, name, what in found:
                print(message(check, name, what, options.moment) + "\n")
            print(f"{len(checks)} question{'s' * (len(checks) != 1)}, {len(found)} with an answer")
            return 1 if found else 0
        troubles, looks, found_in_all = play(database, checks, options.dies)
    with open(SAID, "w", encoding="utf-8", newline="") as file:
        csv.writer(file, lineterminator="\n").writerows([HEADINGS, *troubles])
    at_once = sum(trouble.tell == "now" for trouble in troubles)
    print(f"{looks} looks found something {found_in_all} times. That is {len(troubles)} troubles: "
          f"{at_once} told at once, and {len(troubles) - at_once} for the page in the morning")
    return 0


if __name__ == "__main__":
    sys.exit(main())
