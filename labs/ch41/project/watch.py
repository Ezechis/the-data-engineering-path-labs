"""At half past seven, somebody who does not belong to the evening's work asks whether it is there.

    python src/watch.py 2027-02-15          look, and say what is new
    python src/watch.py 2027-02-05 --try    look only. Nothing is written down

Each file in checks/watch/ is a question, and its answer should be empty. What was found stands in
docs/troubles.csv until it is over, so that each trouble is told once. docs/when-it-rings.md says what to do.
"""

import argparse
import csv
import io
import sys
from datetime import date
from pathlib import Path
from typing import NamedTuple

import duckdb
import safely

DATABASE, RUNS, TROUBLES = "work/markets.duckdb", Path("docs/runs.csv"), Path("docs/troubles.csv")
CHECKS = Path("checks/watch")
WHEN = ("now", "in the morning")


class Check(NamedTuple):
    """One question, and what its first four lines say about it."""

    name: str
    about: str
    tell: str
    who_minds: str
    page: str
    sql: str


class Trouble(NamedTuple):
    """One thing that is wrong, or was. It is over when an evening does not find it any more."""

    check: str
    name: str
    tell: str
    since: str
    over: str


def read_check(place: Path) -> Check:
    """Read one question. If it does not say whom to tell, and when, it is not finished."""
    sql = place.read_text(encoding="utf-8")
    head = dict(line[3:].split(": ", 1) for line in sql.splitlines()[:4] if line.startswith("-- ") and ": " in line)
    missing = [word for word in ("about", "tell", "who minds", "page") if word not in head]
    if missing or head["tell"] not in WHEN:
        raise ValueError(f"{place.name} has to say {', '.join(missing) or 'whether to tell now, or in the morning'}")
    return Check(place.stem, head["about"], head["tell"], head["who minds"], head["page"], sql)


def ask(database: duckdb.DuckDBPyConnection, check: Check, evening: date) -> list[tuple[str, str]]:
    """Ask one question. If it cannot be asked, that is a trouble too, and no good answer."""
    try:
        return database.execute(check.sql, {"evening": evening}).fetchall()
    except duckdb.Error as reason:
        return [("the watch", f"could not ask this question: {str(reason).splitlines()[0]}")]


def look(database: duckdb.DuckDBPyConnection, checks: list[Check], evening: date) -> dict[str, list[tuple[str, str]]]:
    """Ask the questions in their order. If the evening is not there, the others would all ring because of that."""
    found: dict[str, list[tuple[str, str]]] = {}
    for check in checks:
        found[check.name] = ask(database, check, evening)
        if found[check.name] and check == checks[0]:
            break
    return found


def remembered() -> list[Trouble]:
    """Return every trouble that was ever written down."""
    if not TROUBLES.exists():
        return []
    with open(TROUBLES, encoding="utf-8", newline="") as file:
        return [Trouble(**line) for line in csv.DictReader(file)]


def remember(troubles: list[Trouble]) -> None:
    """Write them all down again."""
    text = io.StringIO()
    out = csv.writer(text, lineterminator="\n")
    out.writerows([Trouble._fields, *troubles])
    safely.write(TROUBLES, text.getvalue().encode())


def message(check: Check, name: str, what: str) -> str:
    """Return what a person gets to read."""
    return "\n    ".join([f"Tell {'somebody ' * (check.tell == 'now')}{check.tell}: {name}", f"{check.about}.", f"{what}.",
                          f"Who minds: {check.who_minds}.", f"What to do: docs/when-it-rings.md, \"{check.page}\""])


def compare(checks: list[Check], found: dict[str, list[tuple[str, str]]], known: list[Trouble], evening: date,
            ) -> tuple[list[Trouble], list[str]]:
    """Return the troubles as they are now, and what there is to say: what is new, what is still open, what is over."""
    about = {check.name: check for check in checks}
    now = {(check, name) for check, answers in found.items() for name, _ in answers}
    then = {(old.check, old.name) for old in known if not old.over}
    words = [message(about[check], name, what) for check, answers in found.items() for name, what in answers
             if (check, name) not in then]
    after = []
    for old in known:
        if old.over or (old.check, old.name) in now:
            words += [f"Still open: {old.name}, since {old.since}"] * (not old.over)
        elif old.check in found:                       # it was asked for, and is not there any more
            words.append(f"Over: {old.name}, since {old.since}")
            old = old._replace(over=str(evening))
        after.append(old)
    after += [Trouble(check, name, about[check].tell, str(evening), "") for check, name in sorted(now - then)]
    return after, words


def main(asked: list[str] | None = None) -> int:
    """Look at one evening. The exit code is 1 only if nobody could look."""
    parser = argparse.ArgumentParser(prog="watch")
    parser.add_argument("evening", type=date.fromisoformat, help="such as 2027-02-15")
    parser.add_argument("--try", dest="only_try", action="store_true", help="write nothing down")
    options = parser.parse_args(asked)
    try:
        checks = [read_check(place) for place in sorted(CHECKS.glob("*.sql"))]
        with duckdb.connect(DATABASE, read_only=True) as database:
            database.execute("CREATE TEMP TABLE runs AS SELECT CAST(evening AS DATE) AS evening FROM read_csv($file, header = true)",
                             {"file": RUNS.as_posix()})
            found = look(database, checks, options.evening)
    except (ValueError, OSError, duckdb.Error) as problem:
        print(f"NOBODY HAS LOOKED: {str(problem).splitlines()[0]}", file=sys.stderr)
        return 1
    troubles, words = compare(checks, found, [] if options.only_try else remembered(), options.evening)
    if not options.only_try:
        remember(troubles)
    still = sum(not trouble.over for trouble in troubles)
    print("\n".join([*words, f"{options.evening:%A}, {options.evening.day} {options.evening:%B}: "
                             f"{len(found)} of {len(checks)} questions asked, {still or 'no'} trouble{'s' * (still != 1)} open"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
