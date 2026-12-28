"""Print each trade and the dealer's note beside it."""

import csv

with open("data/notes.csv", encoding="utf-8", newline="") as file:
    for row in csv.DictReader(file):
        print(row["trade_id"], "-", row["note"])
