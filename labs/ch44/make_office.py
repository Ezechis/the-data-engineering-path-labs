"""Play the office from January to April 2027. It writes the lists as they came in, and the folder as it is today.

    in/trades/2027-01-04.csv    the list of one evening. Nobody ever changes it
    in/changes.csv              what was put right later, and why
    in/clients.csv              who the clients are
    folder/2027-01-04.parquet   the same list as it lies in the depot today: whoever put something right wrote it over
    printed/january.txt         the page of 1 February, as it was printed

Everything is invented. Id el-Fitr on 10 and 11 March, Good Friday and Easter Monday are the days as they were expected.
"""

import csv
import random
from collections.abc import Iterable
from datetime import date, timedelta
from decimal import Decimal
from pathlib import Path

import duckdb

FIRST, TODAY = date(2027, 1, 4), date(2027, 4, 14)
CLOSED = {date(2027, 3, 10), date(2027, 3, 11), date(2027, 3, 26), date(2027, 3, 29)}
BRANCHES = {"Abuja": 9, "Kano": 7, "Lagos": 20, "Port Harcourt": 6}
COMPANIES = {"ALPHA": 4120, "CHI": 2385, "HARMATTAN": 1875, "JUTE": 940, "LAGOON": 3310}
CLIENTS = [("0004127", "Adaeze Obi"), ("0020981", "Harmattan Logistics Ltd"), ("0031876", "Halima Yusuf"), ("0047720", "Ibrahim Sani"),
           ("0052216", "Kola Bello"), ("0068812", "Efe Okoh"), ("0073344", "Tamuno Briggs"), ("0091105", "Zainab Musa"), ("0094410", "Blessing Idowu")]
HEAD = ["trade", "day", "branch", "client", "company", "quantity", "naira"]
# came on, which trade (its day, its branch and its place among them), what happens to it, and why
LATER = [
    ("2027-02-03", ("2027-01-29", None, None), "add", "A slip from Kano was found under a printer"),
    ("2027-02-11", ("2027-02-09", "Lagos", 3), "tenth", "Lagos had typed one nought too many"),
    ("2027-02-17", ("2027-01-12", "Lagos", 5), "tenth", "Lagos had typed one nought too many"),
    ("2027-03-08", ("2027-01-22", "Port Harcourt", 2), "take away", "Port Harcourt had entered it twice"),
    ("2027-04-06", ("2027-01-08", "Abuja", 1), "to Kano", "Abuja had booked what belongs to Kano"),
]


def working_days() -> list[date]:
    """Return the days on which there was an evening's list."""
    all_days = [FIRST + timedelta(days=n) for n in range((TODAY - FIRST).days + 1)]
    return [day for day in all_days if day.weekday() < 5 and day not in CLOSED]


def lists() -> dict[str, list[dict[str, str]]]:
    """Return {day: its trades}, as they came in that evening."""
    pick, number, found = random.Random(44), 0, {}
    for day in working_days():
        found[str(day)] = []
        for branch, usual in BRANCHES.items():
            for _ in range(usual + pick.randint(-2, 2)):
                number += 1
                company = pick.choice(sorted(COMPANIES))
                quantity = pick.randint(1, 40) * 100
                price = Decimal(COMPANIES[company] + pick.randint(-150, 150)) / 100 * 10
                found[str(day)].append({"trade": str(100000 + number), "day": str(day), "branch": branch, "client": pick.choice(CLIENTS)[0],
                                        "company": company, "quantity": str(quantity), "naira": str((quantity * price).quantize(Decimal("0.01")))})
    return found


def changes(came: dict[str, list[dict[str, str]]]) -> list[dict[str, str]]:
    """Return what was put right later. Each line holds the whole trade as it should be, or the word "gone"."""
    found = []
    for on, (day, branch, place), what, why in LATER:
        if what == "add":
            row = {"trade": "199001", "day": day, "branch": "Kano", "client": "0091105", "company": "CHI", "quantity": "1500", "naira": "357750.00"}
        else:
            row = dict([row for row in came[day] if row["branch"] == branch][place])
        if what == "tenth":
            row |= {"quantity": str(int(row["quantity"]) // 10), "naira": str((Decimal(row["naira"]) / 10).quantize(Decimal("0.01")))}
        if what == "to Kano":
            row |= {"branch": "Kano"}
        found.append({"came_on": on, "what": {"add": "add", "take away": "take away"}.get(what, "change"), "why": why} | row)
    return found


def write(file: Path, head: list[str], rows: Iterable[dict[str, str]]) -> None:
    """Write a list."""
    file.parent.mkdir(parents=True, exist_ok=True)
    with open(file, "w", encoding="utf-8", newline="") as out:
        writer = csv.DictWriter(out, head, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def page(rows: list[dict[str, str]]) -> str:
    """Return January as a page: one line for each branch, and the total."""
    lines = [f"{'January 2027':<16}{'trades':>8}{'naira':>18}"]
    for branch in [*BRANCHES, "all"]:
        here = [Decimal(row["naira"]) for row in rows if branch in (row["branch"], "all")]
        lines.append(f"{branch:<16}{len(here):>8}{sum(here):>18,.2f}")
    return "\n".join(lines) + "\n"


def main() -> None:
    """Write everything."""
    came = lists()
    later = changes(came)
    for day, rows in came.items():
        write(Path("in/trades", f"{day}.csv"), HEAD, rows)
    write(Path("in/changes.csv"), ["came_on", "what", "why", *HEAD], later)
    write(Path("in/clients.csv"), ["client", "name"], ({"client": number, "name": name} for number, name in CLIENTS))
    Path("printed").mkdir(exist_ok=True)
    Path("printed/january.txt").write_text(page([row for day, rows in came.items() if day < "2027-02" for row in rows]), encoding="utf-8", newline="\n")
    now = {row["trade"]: row for rows in came.values() for row in rows}
    for change in later:
        now[change["trade"]] = {name: change[name] for name in HEAD}
        if change["what"] == "take away":
            del now[change["trade"]]
    Path("folder").mkdir(exist_ok=True)
    write(Path("in/now.csv"), HEAD, now.values())
    with duckdb.connect() as con:
        con.execute("CREATE TABLE now AS SELECT * FROM read_csv('in/now.csv', types = {'client': 'VARCHAR', 'naira': 'DECIMAL(18,2)'})")
        for day in came:
            con.execute(f"COPY (FROM now WHERE day = '{day}' ORDER BY trade) TO 'folder/{day}.parquet'")
    Path("in/now.csv").unlink()


if __name__ == "__main__":
    main()
