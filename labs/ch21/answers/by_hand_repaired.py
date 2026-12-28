"""January's report in Python only, with exact numbers, and with blanks that stay blank."""

import csv
from decimal import ROUND_HALF_UP, Decimal


def read(name):
    """Return the lines of a file in data/, each as a dictionary."""
    with open(f"data/{name}.csv", encoding="utf-8", newline="") as file:
        return list(csv.DictReader(file))


def to_kobo(amount):
    """Round to the nearest kobo. A half goes up, as in SQL."""
    return amount.quantize(Decimal("0.01"), ROUND_HALF_UP)


trades = read("trades")
rates = {line["rate_date"]: Decimal(line["central"])
         for line in read("rates") if line["currency"] == "US DOLLAR"}

earned = sum(to_kobo(int(t["quantity"]) * Decimal(t["price_ngn"]) * Decimal("0.0045"))
             for t in trades)
known = [rates[t["trade_date"]] for t in trades if t["trade_date"] in rates]

print("trades:      ", len(trades))
print("earned:      ", earned)
print("average rate:", sum(known) / len(known), "from", len(known), "trades")
