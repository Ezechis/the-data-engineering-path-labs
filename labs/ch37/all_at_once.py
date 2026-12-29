"""How much of each share changed hands on each day? This is the program that Ada wrote on Friday.

    python all_at_once.py sample.csv
"""

import csv
import sys
from decimal import Decimal

with open(sys.argv[1], encoding="utf-8", newline="") as file:
    lines = list(csv.DictReader(file))

deals = [line for line in lines if line["what"] == "deal"]
totals = {}
for deal in deals:
    key = (deal["moment"][:10], deal["symbol"])
    count, shares, naira = totals.get(key, (0, 0, 0))
    quantity = int(deal["quantity"])
    totals[key] = (count + 1, shares + quantity, naira + quantity * Decimal(deal["price_ngn"]))

for (day, symbol), (count, shares, naira) in sorted(totals.items()):
    print(f"{day}  {symbol:<10}  {count:>6,} deals  {shares:>11,} shares  {naira:>16,.2f} naira")
