"""Make one history of the clients out of every list that has come, so that nothing which was true gets lost.

    python history.py                 the lists in data/clients/, and the slips of the front desk
    python history.py --lists-only    the lists alone

The history has one line for each client and each stretch of time. A line is valid from its first day, and until the
day on which the next one begins. It goes into the table client_history. What happens when something changes is
decided in RULES. The number of a client is not there, because it never changes: it says who it is.
"""

import csv
import sys
from dataclasses import astuple, dataclass, replace
from datetime import date
from pathlib import Path

import duckdb

DATABASE = "year.duckdb"
LISTS = Path("data/clients")
SLIPS = Path("data/slips.csv")
RULES = {"name": "write over", "city": "new line", "risk_profile": "new line"}
BEGINNING = date(2026, 1, 1)  # what was before our year, we do not know
OPEN_END = date(9999, 12, 31)  # nobody has told us anything else yet


@dataclass(frozen=True)
class Line:
    """What was true of one client, from one day until another."""

    client_no: str
    name: str
    city: str
    risk_profile: str
    valid_from: date
    valid_until: date = OPEN_END


@dataclass(frozen=True)
class Slip:
    """What a client told the front desk: what is new, since when, and the day on which the firm was told."""

    client_no: str
    what: str
    new_value: str
    true_from: date
    told_on: date


def change(lines: list[Line], what: str, value: str, day: date) -> list[Line]:
    """Return the lines of one client after a change."""
    if RULES[what] == "write over":
        return [replace(line, **{what: value}) for line in lines]
    *earlier, last = lines
    if getattr(last, what) == value:
        return lines
    if day < last.valid_from:
        raise ValueError(f"{last.client_no}: something changed on {day}, before the last line begins. Look at it by hand")
    if day == last.valid_from:
        return [*earlier, replace(last, **{what: value})]
    return [*earlier, replace(last, valid_until=day), replace(last, **{what: value}, valid_from=day)]


def apply(history: dict[str, list[Line]], rows: list[dict], day: date, slips: list[Slip]) -> tuple[dict, list[str]]:
    """Return the history after one more list, and what is new in it. Slips count if they were written before that day."""
    now, news = dict(history), []

    def put(number: str, what: str, value: str, since: date) -> None:
        old = getattr(now[number][-1], what)
        if old != value:
            now[number] = change(now[number], what, value, since)
            news.append(f"{number} {what}: {old} -> {value}, "
                        + ("in every line" if RULES[what] == "write over" else f"from {since}"))

    known = [slip for slip in slips if slip.told_on < day]
    opened = {slip.client_no: slip.true_from for slip in known if slip.what == "opened"}
    for slip in known:
        if slip.what != "opened" and slip.client_no in now:
            put(slip.client_no, slip.what, slip.new_value, slip.true_from)
    for row in rows:
        number = row["client_no"]
        if number not in now:
            since = opened.get(number, day) if history else BEGINNING
            now[number] = [Line(**row, valid_from=since)]
            news.append(f"{number} is new, from {since}")
        for what in RULES:
            put(number, what, row[what], day)
    gone = sorted(set(now) - {row["client_no"] for row in rows})
    news += [f"{number} is not on this list. Somebody has to say why" for number in gone]
    return now, news


def read_lists(folder: Path) -> list[tuple[date, list[dict]]]:
    """Return every list with its day, the oldest first."""
    return [(date.fromisoformat(file.stem), list(csv.DictReader(file.open(encoding="utf-8", newline=""))))
            for file in sorted(folder.glob("*.csv"))]


def read_slips(file: Path) -> list[Slip]:
    """Return the slips of the front desk, in the order in which they were written."""
    rows = csv.DictReader(file.open(encoding="utf-8", newline=""))
    slips = [Slip(row["client_no"], row["what"], row["new_value"], date.fromisoformat(row["true_from"]),
                  date.fromisoformat(row["told_on"])) for row in rows]
    return sorted(slips, key=lambda slip: slip.told_on)


def make(lists: list[tuple[date, list[dict]]], slips: list[Slip]) -> tuple[list[Line], list[tuple[date, int, list[str]]]]:
    """Return all lines, and what each list has brought. A slip is used once, with the first list that comes after it."""
    history, reports, before = {}, [], date.min
    for day, rows in lists:
        new_slips = [slip for slip in slips if before <= slip.told_on < day]
        history, news = apply(history, rows, day, new_slips)
        reports.append((day, len(rows), news))
        before = day
    return [line for number in sorted(history) for line in history[number]], reports


def write(place: str, lines: list[Line]) -> None:
    """Put the history into a database, in one transaction."""
    with duckdb.connect(place) as database:
        database.execute("BEGIN")
        database.execute("""
            CREATE OR REPLACE TABLE client_history (
                client_no VARCHAR, name VARCHAR, city VARCHAR, risk_profile INTEGER,
                valid_from DATE, valid_until DATE, PRIMARY KEY (client_no, valid_from))""")
        database.executemany("INSERT INTO client_history VALUES (?, ?, ?, ?, ?, ?)", [astuple(line) for line in lines])
        database.execute("COMMIT")
    print(f"client_history: {len(lines)} lines for {len({line.client_no for line in lines})} clients")


def show(reports: list[tuple[date, int, list[str]]]) -> None:
    """Print what each list has brought. The first one is the beginning, so everything in it is new."""
    for day, clients, news in reports:
        print(f"{day}: {clients} clients on the list")
        for sentence in news if day != reports[0][0] else []:
            print(f"  {sentence}")


def main(*words: str) -> int:
    """Make the history from the beginning, and write it."""
    lines, reports = make(read_lists(LISTS), [] if "--lists-only" in words else read_slips(SLIPS))
    show(reports)
    write(DATABASE, lines)
    return 0


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:]))
