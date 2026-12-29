"""What did a client read this week, and what should have been in the letters?

    python letters.py 0060214
"""

import csv
import sys
from datetime import datetime
from decimal import Decimal
from pathlib import Path

import steps

HERE = Path(__file__).resolve().parent


def right(evening: str, client: str) -> Decimal:
    """Work out what an account was worth on an evening, with the exchange's true prices."""
    price = {line["symbol"]: Decimal(line["close"]) for line in steps.read(HERE / "exchange" / "closing.csv") if line["day"] == evening}
    held = {line["symbol"]: int(line["quantity"]) for line in steps.read(HERE / "office" / "holdings.csv") if line["client_no"] == client}
    for line in steps.read(HERE / "office" / "trades.csv"):
        if line["client_no"] == client and line["trade_date"] <= evening:
            held[line["symbol"]] += int(line["quantity"]) * (1 if line["side"] == "BUY" else -1)
    return sum(quantity * price[symbol] for symbol, quantity in held.items())


def main(client: str) -> None:
    """Lay the letters beside the truth."""
    letters = {line["evening"]: line for line in steps.read(steps.POST) if line["client_no"] == client}
    days = sorted({line["day"] for line in steps.read(HERE / "exchange" / "closing.csv")})[1:]
    print("evening          sent    the letter says   it should have said")
    for day in days:
        name, letter = f"{datetime.fromisoformat(day):%A}", letters.get(day)
        said = f"{letter['sent_at'][11:]}  ₦{Decimal(letter['naira']):>14,}" if letter else "no letter             "
        wrong = "" if letter and Decimal(letter["naira"]) == right(day, client) else "   <-"
        print(f"{name:<15}  {said}   ₦{right(day, client):>14,}{wrong}")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    try:
        main(sys.argv[1])
    except (OSError, csv.Error) as problem:
        sys.exit(f"{problem}")
