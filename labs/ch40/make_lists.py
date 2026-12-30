"""Play the exchange: write its lists of closing prices from 2 November 2026 to 2 February 2027.

    python make_lists.py        (bash begin.sh does it)

The exchange, the twenty companies and every price are invented. The two rules are real: a price moves by at
most 10 per cent in a day, and it moves only if at least 100,000 shares were dealt. The days off are real too.
Nine things go wrong, and what_was_wrong.csv says which. Do not look into it before the chapter asks you to.
"""

import csv
import random
from datetime import date, timedelta
from decimal import Decimal
from pathlib import Path

LISTS, AGAIN = Path("lists"), Path("sent_again")
FIRST, LAST = date(2026, 11, 2), date(2027, 2, 2)
CLOSED = {date(2026, 12, 25), date(2026, 12, 28), date(2027, 1, 1)}
HEADINGS = ["symbol", "before", "close", "shares", "deals", "naira"]
ASKED_FOR = {date(2026, 11, 26), date(2026, 12, 17), date(2027, 1, 6), date(2027, 2, 2)}      # lists that it sends once more
ENOUGH = 100_000                                              # fewer shares than this do not move a price
KOBO = Decimal("0.01")
# Symbol, sector, price in naira on 2 November 2026, and how often somebody deals in it
COMPANIES = [
    ("ALPHACEM", "Building", 478.0, "busy"), ("BETAOIL", "Oil and gas", 87.2, "busy"),
    ("CHIBANK", "Banks", 74.9, "busy"), ("DELTAFOODS", "Food", 15.3, "busy"),
    ("EKOINSURE", "Insurance", 1.25, "often"), ("FALCONREIT", "Property", 7.1, "often"),
    ("GARDENAGRO", "Farming", 24.0, "seldom"), ("GREENAGRO", "Farming", 4.95, "busy"),
    ("HARBOURPORT", "Transport", 31.5, "often"), ("IROKOTIMBER", "Building", 3.4, "often"),
    ("JOSPLASTICS", "Building", 12.8, "often"), ("KANOMILLS", "Food", 9.65, "often"),
    ("LEKKIHOMES", "Property", 2.15, "often"), ("MAKURDISOY", "Farming", 0.85, "seldom"),
    ("NIGERFERRY", "Transport", 4.2, "seldom"), ("OWERRIPAPER", "Building", 1.1, "seldom"),
    ("PHMARINE", "Transport", 6.75, "seldom"), ("QUAIRON", "Building", 15.0, "seldom"),
    ("RIVERSBREW", "Food", 38.0, "seldom"), ("SOKOTOSALT", "Food", 2.6, "seldom"),
]
CHANCE = {"busy": 1.0, "often": 0.6, "seldom": 0.09}         # that anybody deals in it on a day
MOST = {"busy": 0.025, "often": 0.04, "seldom": 0.06}        # the largest usual move
with open("last_week.csv", encoding="utf-8", newline="") as told:       # the last week of January, as Lab 38 has it
    KNOWN = {(date.fromisoformat(line["day"]), line["symbol"]): Decimal(line["close"]) for line in csv.DictReader(told)}


def open_days() -> list[date]:
    """Return every day on which the exchange was open."""
    days = (FIRST + timedelta(days=many) for many in range((LAST - FIRST).days + 1))
    return [day for day in days if day.weekday() < 5 and day not in CLOSED]


def kobo(naira: float | Decimal) -> Decimal:
    """Round to a kobo."""
    return Decimal(naira).quantize(KOBO)


def true_lists() -> dict[date, list[list]]:
    """Return what really happened on each day. Nothing is wrong yet."""
    dice = random.Random(40)
    price = {symbol: kobo(start) for symbol, _, start, _ in COMPANIES}
    days = open_days()
    lists = {}
    for number, day in enumerate(days):
        rows = []
        for symbol, _, _, how_often in COMPANIES:
            before = close = price[symbol]
            shares = deals = 0
            spoken = (day, symbol) in {(date(2027, 1, 14), "FALCONREIT"), (date(2027, 1, 18), "QUAIRON"), (date(2026, 11, 12), "HARBOURPORT")}
            if spoken or dice.random() < CHANCE[how_often]:
                shares = int(20_000 + dice.random() * (1_900_000 if how_often == "busy" else 380_000))
                deals = 1 + int(dice.random() * (280 if how_often == "busy" else 19))
                move = (dice.random() * 2 - 1) * MOST[how_often]
                if how_often == "busy":
                    shares, deals = shares + ENOUGH, deals + 40
                if (day, symbol) == (date(2027, 1, 18), "QUAIRON"):      # nobody has dealt in it for weeks, and then this
                    shares, deals, move = 250_000, 4, 0.0947
                if spoken:
                    shares = max(shares, 132_400)
                goal = next((KNOWN[d, symbol] for d in days[number:] if (d, symbol) in KNOWN), None)
                if goal and (day, symbol) in KNOWN:
                    close = goal
                elif shares >= ENOUGH:
                    close = kobo(before * Decimal(1 + move))
                    if goal:                                              # drift towards the week that is known
                        left = 1 + next(n for n, d in enumerate(days[number:]) if (d, symbol) in KNOWN)
                        close = kobo(close * (goal / close) ** (Decimal(1) / left))
            on_average = before + (close - before) * Decimal(dice.random())        # the price moved during the day
            naira = kobo(on_average * shares * Decimal(1 + (dice.random() - 0.5) * 0.02))
            rows.append([symbol, before, close, shares, deals, naira])
            price[symbol] = close
        lists[day] = rows
    return lists


def our_trades(lists: dict[date, list[list]]) -> list[list]:
    """Return what our own firm dealt: a few trades a day, at a price near the closing price."""
    dice = random.Random(41)
    trades = []
    for day, rows in lists.items():
        for symbol, _, close, shares, _, _ in rows:
            if shares > 400_000 and dice.random() < 0.45:
                trades.append([day, symbol, dice.choice(["BUY", "SELL"]), 100 * dice.randrange(5, 300),
                               kobo(close * Decimal(1 + (dice.random() - 0.5) * 0.012))])
    chibank = next(row for row in lists[LAST] if row[0] == "CHIBANK")
    trades = [trade for trade in trades if (trade[0], trade[1]) != (LAST, "CHIBANK")]
    trades.append([LAST, "CHIBANK", "BUY", 40_000, kobo(chibank[2] * Decimal("1.004"))])
    seen = next(row for row in lists[date(2027, 1, 21)] if row[0] == "CHIBANK")
    trades = [trade for trade in trades if (trade[0], trade[1]) != (date(2027, 1, 21), "CHIBANK")]
    trades.append([date(2027, 1, 21), "CHIBANK", "SELL", 12_500, kobo(seen[2] * Decimal("0.998"))])
    return sorted(trades)


def go_wrong(day: date, headings: list[str], rows: list[list]) -> tuple[list[str], list[list], str]:
    """Return the list as it was sent on that day, and what is wrong with it."""
    def changed(symbol: str, close: Decimal) -> list[list]:
        return [[s, b, close if s == symbol else c, *rest] for s, b, c, *rest in rows]

    close = {row[0]: row[2] for row in rows}
    match (day.isoformat()):
        case "2026-11-12":
            again = [row[:] for row in rows if row[0] == "HARBOURPORT"]
            again[0][2] = again[0][1]
            return headings, rows + again, "HARBOURPORT is there twice, with two prices"
        case "2026-11-26":
            return headings, rows[:9], "the line broke off after nine companies"
        case "2026-12-08":
            return headings, changed("GARDENAGRO", close["GARDENAGRO"] * 100), "a point slipped"
        case "2026-12-17":
            return [*headings[:-1], "turnover"], rows, "a column has another name"
        case "2027-01-06":
            return headings, [], "nothing came"
        case "2027-01-14":
            return headings, [row for row in rows if row[0] != "FALCONREIT"], "FALCONREIT is missing"
        case "2027-01-21":
            return headings, changed("CHIBANK", close["CHIBANK"] + 2), "a price is wrong by two naira"
        case "2027-02-02":
            return headings, [[s, b, b, 0, 0, kobo(0)] for s, b, *_ in rows], "the list was written from an empty page"
    return headings, rows, ""


def write(path: Path, headings: list[str], rows: list[list]) -> None:
    """Write a CSV file, with the same line ends on every computer."""
    with open(path, "w", encoding="utf-8", newline="") as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow(headings)
        writer.writerows(rows)


def main() -> None:
    """Write the lists, the exchange's own totals, our own trades, and the companies."""
    LISTS.mkdir(exist_ok=True)
    AGAIN.mkdir(exist_ok=True)
    lists = true_lists()
    wrong = []
    for day, rows in lists.items():
        headings, sent, what = go_wrong(day, HEADINGS, rows)
        if what:
            wrong.append([day, what])
        if sent:
            write(LISTS / f"{day}.csv", headings, sent)
        if day in ASKED_FOR:
            write(AGAIN / f"{day}.csv", HEADINGS, rows)
    write(Path("totals.csv"), ["day", "deals", "shares", "naira"],
          [[day, sum(row[4] for row in rows), sum(row[3] for row in rows), sum(row[5] for row in rows)] for day, rows in lists.items()])
    write(Path("ours.csv"), ["day", "symbol", "side", "quantity", "price_ngn"], our_trades(lists))
    write(Path("companies.csv"), ["symbol", "sector"], [[symbol, sector] for symbol, sector, _, _ in COMPANIES])
    write(Path("what_was_wrong.csv"), ["day", "what"], wrong)
    print(f"{len(list(LISTS.glob('*.csv')))} lists, from {FIRST} to {LAST}")


if __name__ == "__main__":
    main()
