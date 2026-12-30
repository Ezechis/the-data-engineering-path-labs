"""Bring everything that has come in since, in the order in which it came: each evening, and each thing that was put right.

On the last evening of a month it writes down which version that was, as Mr Ekanem would.
"""

import csv
from pathlib import Path

from lake import TYPES, newest, one_line, open_lake

con = open_lake()
con.execute("CREATE TABLE IF NOT EXISTS month_ends (month VARCHAR, version INTEGER)")
con.execute("CREATE TABLE IF NOT EXISTS clients AS FROM read_csv('in/clients.csv', types = {'client': 'VARCHAR'})")
there = {str(day) for (day,) in con.execute("SELECT DISTINCT day FROM trades").fetchall()}
days = sorted(file.stem for file in Path("in/trades").glob("*.csv"))
with open("in/changes.csv", encoding="utf-8", newline="") as opened:
    later = list(csv.DictReader(opened))


def put_right(change: dict[str, str]) -> None:
    """Do to the table what one line of changes.csv says."""
    with one_line(con, "Tunde", f"{change['came_on']}: {change['why']}"):
        if change["what"] in ("change", "take away"):
            con.execute("DELETE FROM trades WHERE trade = ?", [change["trade"]])
        if change["what"] in ("change", "add"):
            con.execute("INSERT INTO trades VALUES (?, ?, ?, ?, ?, ?, ?)", [change[name] for name in ("trade", "day", "branch", "client", "company", "quantity", "naira")])


for place, day in enumerate(days):
    if day in there:
        continue
    for change in later:
        if change["came_on"] == day:
            put_right(change)
    with one_line(con, "Ada", f"Evening of {day}"):
        con.execute(f"INSERT INTO trades FROM read_csv('in/trades/{day}.csv', {TYPES})")
    following = days[place + 1] if place + 1 < len(days) else day
    if following[:7] != day[:7]:
        version = newest(con)
        with one_line(con, "Mr Ekanem", f"{day[:7]} is closed: it was version {version}"):
            con.execute("INSERT INTO month_ends VALUES (?, ?)", [day[:7], version])
print(f"The register is at version {newest(con)}.")
