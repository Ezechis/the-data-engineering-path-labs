"""Four checks that fit nearly every answer: some rows, one row for each key, no blanks, and the right total."""

import sys
from pathlib import Path

import duckdb


def faults(database, question, key, never_blank=(), totals=None, everyone=None):
    """Return what is wrong with an answer, one sentence for each fault.

    totals names a column, and a second question that gives its sum in a simpler way.
    everyone is a question that lists each key that must be in the answer.
    """
    answer = f"({question.strip().rstrip(';')})"
    found = []

    def one(sql):
        return database.execute(sql).fetchone()[0]

    if one(f"SELECT count(*) FROM {answer}") == 0:
        found.append("there are no rows")
    repeats = f"SELECT {key} FROM {answer} GROUP BY {key} HAVING count(*) > 1"
    twice = one(f"SELECT count(*) FROM ({repeats})")
    if twice:
        found.append(f"{key} comes more than once in {twice} cases")
    if everyone:
        shown = f"SELECT {key} FROM {answer}"
        for words, first, second in (("missing", everyone, shown), ("not expected", shown, everyone)):
            many = one(f"SELECT count(*) FROM (({first}) EXCEPT ({second}))")
            if many:
                found.append(f"{key} is {words} in {many} cases")
    for column in (*key.split(", "), *never_blank):
        blanks = one(f"SELECT count(*) - count({column}) FROM {answer}")
        if blanks:
            found.append(f"{column} is blank in {blanks} rows")
    for column, simpler in (totals or {}).items():
        here, there = one(f"SELECT sum({column}) FROM {answer}"), one(simpler)
        if here != there:
            found.append(f"{column} adds up to {here}, and should be {there}")
    return found


def main():
    """Check two reports on the January data."""
    simpler = "SELECT sum(quantity * price_ngn) FROM trades"
    how_many = "SELECT count(*) FROM trades"
    with duckdb.connect("brokerage.duckdb", read_only=True) as database:
        for file, key, totals, everyone in (
            ("inherited/final_report_v3_USE_THIS.sql", "name", {"n": how_many, "x": simpler},
             "SELECT name FROM clients WHERE client_no IN (SELECT client_no FROM trades)"),
            ("clients_in_january.sql", "client_no", {"trades": how_many, "naira": simpler},
             "SELECT client_no FROM trades"),
        ):
            print(file)
            question = Path(file).read_text(encoding="utf-8")
            for fault in faults(database, question, key, totals=totals, everyone=everyone) or ["nothing found"]:
                print("   ", fault)


if __name__ == "__main__":
    sys.exit(main())
