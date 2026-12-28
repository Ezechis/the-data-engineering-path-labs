"""Average the central rate for each currency. This one never stops. Do not copy it."""

import csv
import sys

rates = {}
with open(sys.argv[1], encoding="utf-8", newline="") as file:
    for row in csv.DictReader(file):
        try:
            central = float(row["central"])
            if row["currency"] not in rates:
                rates[row["currency"]] = []
            rates[row["currency"]].append(central)
        except:
            pass

for name in sorted(rates):
    average = sum(rates[name]) / len(rates[name])
    print(f"{name:<16} {average:.2f}")
