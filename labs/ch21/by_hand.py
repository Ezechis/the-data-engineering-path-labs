"""January's report, in Python only. It reads the files, and does all the sums itself."""

import csv


def read(name):
    """Return the lines of a file in data/, each as a dictionary."""
    with open(f"data/{name}.csv", encoding="utf-8", newline="") as file:
        return list(csv.DictReader(file))


trades = read("trades")
rates = {line["rate_date"]: float(line["central"])
         for line in read("rates") if line["currency"] == "US DOLLAR"}

earned = 0
all_rates = 0
for trade in trades:
    earned += round(int(trade["quantity"]) * float(trade["price_ngn"]) * 0.0045, 2)
    all_rates += rates.get(trade["trade_date"], 0)

print("trades:      ", len(trades))
print("earned:      ", earned)
print("average rate:", all_rates / len(trades))
