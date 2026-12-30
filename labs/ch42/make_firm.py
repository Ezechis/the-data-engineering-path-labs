"""Make what has reached the firm by Friday morning, 26 February 2027, and what is still to come.

    python make_firm.py          writes in/, deliveries/, asked.csv and asked_in_march.csv

Everything is invented, and it comes out the same every time.
"""

import csv
import random
from datetime import date, datetime, timedelta
from pathlib import Path

DAYS = [date(2027, 2, 15) + timedelta(days=n) for n in range(12) if n % 7 < 5]
TODAY = DAYS[-1]                                           # its list, its rates and its trades come this evening
SHARES = {"ALPHACEM": 486.0, "BETAOIL": 97.5, "CHIBANK": 79.6, "DELTAFOODS": 12.4, "EKOINSURE": 1.25, "FALCONREIT": 96.0}
SECTORS = {"ALPHACEM": "Industrial Goods", "BETAOIL": "Oil and Gas", "CHIBANK": "Banking", "DELTAFOODS": "Consumer Goods",
           "EKOINSURE": "Insurance", "FALCONREIT": "Real Estate"}
CLIENTS = [("0004127", "Adaeze Obi", "Abuja"), ("0013350", "Kola Bello", "Ibadan"), ("0020981", "Halima Yusuf", "Kano"),
           ("0031744", "Ifeoma Udo", "Onitsha"), ("0052216", "Kola Bello", "Abuja"), ("0068802", "Ibrahim Sani", "Kano")]
BRANCHES = ["LAG", "LAG", "ABJ", "KAN", "ONI"]

# Who asks the database for something, and how often. The database writes all of this down by itself.
PAGE = "SELECT day, turnover, dollars FROM evening_page ORDER BY day DESC LIMIT 1"
ASKS = [
    ("the page", "18:42", range(5), PAGE),
    ("emeka", "10:15", (1, 3), "SELECT symbol, close FROM prices WHERE day >= current_date - 5"),
    ("hadiza.s", "16:20", (4,), "SELECT day, turnover FROM branch_days WHERE branch = 'KAN'"),
    ("r.adeniyi", "08:00", (4,), Path("drawer/friday.sql").read_text(encoding="utf-8").split("\n", 1)[1].strip().rstrip(";")),
    ("front.desk", "09:05", (0, 2), "SELECT name, day, naira FROM client_letters WHERE client_no = '0031744'"),
]


def write(name: str, headings: list[str], rows: list[tuple]) -> None:
    """Write one CSV file, with the same line endings everywhere."""
    with open(name, "w", encoding="utf-8", newline="") as file:
        csv.writer(file, lineterminator="\n").writerows([headings, *rows])


def deliveries(prices: list[tuple]) -> None:
    """Make the exchange's last five lists, each as it came. Not every one of them is as it should be."""
    Path("deliveries").mkdir(exist_ok=True)
    signs = []
    for day in DAYS[-5:]:
        headings, rows = ["day", "symbol", "close", "deals"], [list(row) for row in prices if row[0] == day]
        if day.day == 23:                                  # another column
            headings, rows = [*headings, "high"], [[*row, f"{float(row[2]) * 1.01:.2f}"] for row in rows]
        if day.day == 24:                                  # a price is missing
            rows[4][2] = ""
        if day.day == 26:                                  # a better name
            headings[2] = "closing_price"
        write(f"deliveries/{day}.csv", headings, rows)
        signs.append((f"{day}.csv", f"{day} {'18:24' if day.day == 25 else '17:51'}:00"))
    write("deliveries/signs.txt", ["file", "sign_at"], signs)


def main() -> None:
    """Make the lists, the trades, and the book of questions."""
    dice = random.Random(42)
    Path("in").mkdir(exist_ok=True)
    prices, now = [], dict(SHARES)
    for day in DAYS:
        for symbol in SHARES:
            now[symbol] = round(now[symbol] * (1 + dice.choice([0, 0, 0.01, -0.01, 0.02])), 2)
            prices.append((day, symbol, f"{now[symbol]:.2f}", dice.randint(40, 900)))
    write("in/exchange_list.csv", ["day", "symbol", "close", "deals"], [row for row in prices if row[0] < TODAY])

    rates, dollar = [], 1391.0
    for day in DAYS[:-1]:
        dollar = round(dollar + dice.uniform(-6, 6), 2)
        rates += [(day, "US DOLLAR", f"{dollar:.4f}"), (day, "EURO", f"{dollar * 1.17:.4f}"), (day, "CFA", f"{dollar / 560:.4f}")]
    write("in/dollar_rates.csv", ["day", "currency", "central"], rates)

    close, trades = {(day, symbol): float(price) for day, symbol, price, _ in prices}, []
    for day in DAYS[:-1]:
        for _ in range(dice.randint(7, 11)):
            client, symbol = dice.choice(CLIENTS)[0], dice.choice(list(SHARES))
            price = round(close[day, symbol] * dice.choice([0.99, 1, 1, 1.01]), 2)
            trades.append((f"T-{2001 + len(trades)}", day, dice.choice(BRANCHES), client, symbol, dice.choice([100, 500, 1000, 2500, 4000]), f"{price:.2f}"))
    write("in/trades.csv", ["trade_id", "day", "branch", "client_no", "symbol", "quantity", "price_ngn"], trades)
    write("in/clients.csv", ["client_no", "name", "city"], CLIENTS)
    write("in/companies.csv", ["symbol", "sector"], list(SECTORS.items()))
    held = [(client, symbol, dice.choice([500, 1500, 8000, 20000])) for client, _, _ in CLIENTS for symbol in dice.sample(list(SHARES), 3)]
    write("in/holdings.csv", ["client_no", "symbol", "quantity"], held)

    asked = []
    for day in (date(2027, 2, 1) + timedelta(days=n) for n in range(25)):
        for who, clock, weekdays, question in ASKS:
            if day.weekday() in weekdays:
                asked.append((datetime.fromisoformat(f"{day} {clock}"), who, question))
    write("asked.csv", ["asked_at", "who", "question"], sorted(asked))
    deliveries(prices)
    after = []
    for day in (date(2027, 3, 1) + timedelta(days=n) for n in range(31)):
        for who, clock, weekdays, question in ASKS:
            if day.weekday() in weekdays:
                if who == "r.adeniyi" and day >= date(2027, 3, 19):      # by then the sheet has the new name in it
                    question = question.replace("rate", "naira_per_dollar")
                after.append((datetime.fromisoformat(f"{day} {clock}"), who, question))
    write("asked_in_march.csv", ["asked_at", "who", "question"], sorted(after))


if __name__ == "__main__":
    main()
