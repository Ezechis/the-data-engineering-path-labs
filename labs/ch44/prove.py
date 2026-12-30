"""Work out every version once more from the lists as they came in, without the register, and compare.

The lists are read with nothing but Python. DuckLake is asked only for its side of the comparison.
"""

import csv
from collections import defaultdict
from decimal import Decimal
from pathlib import Path

from lake import month_ends, open_lake, renamed


def read(file: Path) -> list[dict[str, str]]:
    """Return the rows of a list."""
    with open(file, encoding="utf-8", newline="") as opened:
        return list(csv.DictReader(opened))


def expected() -> dict[str, dict[str, tuple[int, Decimal]]]:
    """Return {reason of the version: {branch: (trades, naira)}}, for each evening and each thing that was put right."""
    now, found = {}, {}
    later = read(Path("in/changes.csv"))

    def note(reason: str) -> None:
        sums = defaultdict(lambda: (0, Decimal(0)))
        for row in now.values():
            number, naira = sums[row["branch"]]
            sums[row["branch"]] = (number + 1, naira + Decimal(row["naira"]))
        found[reason] = dict(sums)

    for file in sorted(Path("in/trades").glob("*.csv")):
        for change in (row for row in later if row["came_on"] == file.stem):
            now.pop(change["trade"], None)
            if change["what"] != "take away":
                now[change["trade"]] = change
            note(f"{file.stem}: {change['why']}")
        now |= {row["trade"]: row for row in read(file)}
        note(f"Evening of {file.stem}")
    return found


def main() -> None:
    """Compare every version that has a reason we know."""
    con, wanted, good, asked = open_lake(), expected(), 0, 0
    better_name = renamed(con)
    for version, reason in con.execute("SELECT snapshot_id, commit_message FROM firm.snapshots() ORDER BY 1").fetchall():
        if reason not in wanted:
            continue
        money = "naira" if version < better_name else "naira_paid"
        rows = con.execute(f"SELECT branch, count(*), sum({money}) FROM trades AT (VERSION => {version}) GROUP BY branch").fetchall()
        asked += 1
        good += {branch: (number, naira) for branch, number, naira in rows} == wanted[reason]
        if {branch: (number, naira) for branch, number, naira in rows} != wanted[reason]:
            print(f"  version {version} is different: {reason}")
    print(f"{asked} versions asked. {good} are what the lists say.")
    evenings = con.execute("SELECT snapshot_id, commit_message FROM firm.snapshots()").fetchall()
    for month, version in month_ends(con).items():
        print(f"  {month} is version {version}: {dict(evenings).get(version, 'IT IS GONE')}")


if __name__ == "__main__":
    main()
