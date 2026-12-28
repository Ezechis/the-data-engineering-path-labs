"""Make up the trades of three months, and write them to work/trades.csv.

200,000 trades on the 63 working days from January to March 2026, in the order in which they were made.
Everything is invented by a formula, and the same every time.
"""

import csv
import random
from datetime import date, timedelta
from pathlib import Path

MANY = 200_000
COLUMNS = ["trade_no", "traded_on", "clock", "symbol", "side", "quantity", "price", "client_no", "broker", "remark"]
SHARES = {"ALPHABANK": 24.10, "BETAOIL": 96.05, "CROWNCEM": 41.30, "DELTAFOODS": 12.90, "EKOPOWER": 7.45, "FALCONTEL": 212.00,
          "GOLDENAGRO": 58.70, "HARBOURLOG": 18.25, "IROKOMEDIA": 3.80, "JOSMINES": 77.60, "KANOTEX": 9.15, "LAGOSREIT": 33.40}
BROKERS = ["Adeyemi", "Bakare", "Chukwu", "Danjuma", "Effiong", "Falana", "Garba", "Hassan"]
WORDS = ("client rang twice and asked for the price first sell only above limit please confirm by phone before noon "
         "part of a larger order split over several days see letter from the bank wants a receipt by post").split()


def working_days() -> list[date]:
    """Return the days on which the exchange was open. (Holidays are left out of this story.)"""
    days = (date(2026, 1, 1) + timedelta(number) for number in range(90))
    return [day for day in days if day.weekday() < 5 and day != date(2026, 1, 1)]


def trades(many: int = MANY) -> list[tuple]:
    """Return the trades in the order in which they were made."""
    chance, days, symbols, rows = random.Random(28), working_days(), list(SHARES), []
    opens = 10 * 3600
    for number in range(many):
        day = days[number * len(days) // many]
        first = -(-days.index(day) * many // len(days)) if number == 0 or rows[-1][1] != day else first
        second = opens + (number - first) * 16_000 * len(days) // many
        symbol = symbols[int(len(symbols) * chance.random() ** 1.5)]
        rows.append((number + 1, day, f"{second // 3600:02}:{second // 60 % 60:02}:{second % 60:02}", symbol, chance.choice("BS"),
                     chance.randrange(1, 5_001), f"{SHARES[symbol] * (0.9 + 0.2 * chance.random()):.2f}",
                     f"{int(2_000 * chance.random()) + 1:07}", chance.choice(BROKERS), " ".join(chance.choices(WORDS, k=10))))
    return rows


def main() -> None:
    """Write the file."""
    Path("work").mkdir(exist_ok=True)
    with open("work/trades.csv", "w", encoding="utf-8", newline="") as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow(COLUMNS)
        writer.writerows(trades())
    print(f"wrote work/trades.csv: {MANY:,} trades, {Path('work/trades.csv').stat().st_size:,} bytes")


if __name__ == "__main__":
    main()
