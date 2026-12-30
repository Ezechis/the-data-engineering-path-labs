"""Play six weeks at the firm, from Monday 4 January 2027 to the morning of Monday 15 February.

    python make_month.py        (bash begin.sh does it)

month/lines.csv        every trade: which branch, when it was typed in, and when it reached Lagos
month/letters.csv      every letter to a client: when it was written, and when it left
month/runs.csv         one line for each step of each evening
month/disk.csv         how full the disk is, every half hour
month/half_hours.csv   every half hour in which the branches are open

Everything is invented, by formulas with fixed seeds.
"""

import csv
import random
from datetime import date, datetime, time, timedelta
from pathlib import Path

MONTH = Path("month")
FIRST, NOW = date(2027, 1, 4), datetime(2027, 2, 15, 9, 20)
OPEN, SHUT = 8, 16                                                 # the branches, on days from Monday to Friday
MANY = {"LAG": 26, "ABJ": 14, "KAN": 9, "ONI": 6}                   # trades on a usual day
CUT = datetime(2027, 2, 3, 16, 40)                                  # when the line to Kano was cut
MIXED = date(2027, 2, 9)                                            # a new colleague in Abuja picks the wrong branch
ENOUGH = 60                                                         # letters that the machine can send in one evening
HUNG = date(2027, 2, 11)                                            # a step that would not end


def write(name: str, headings: list[str], rows: list) -> None:
    """Write one of the files."""
    with open(MONTH / name, "w", encoding="utf-8", newline="") as file:
        csv.writer(file, lineterminator="\n").writerows([headings, *rows])


def days() -> list[date]:
    """Return every day from Monday to Friday. There was no holiday in these six weeks."""
    every = (FIRST + timedelta(days=many) for many in range((NOW.date() - FIRST).days + 1))
    return [day for day in every if day.weekday() < 5]


def lines(dice: random.Random) -> list[list]:
    """Return the trades. What Kano types in after the line was cut has not reached Lagos."""
    rows = []
    for day in days():
        for branch, usual in MANY.items():
            if branch == "LAG" and datetime.combine(day, time(12)) > CUT:
                usual += 8                                          # clients of Kano who phone Lagos instead
            for _ in range(max(0, round(dice.gauss(usual, usual**0.5 * 0.7)))):
                typed = datetime.combine(day, time(OPEN)) + timedelta(seconds=dice.randrange((SHUT - OPEN) * 3600))
                arrived = typed + timedelta(seconds=dice.randrange(5, 90))
                if typed > NOW:
                    continue
                if branch == "KAN" and arrived > CUT:
                    continue
                rows.append([arrived, "ONI" if branch == "ABJ" and day == MIXED and dice.random() < 0.7 else branch])
    return sorted(rows)


def letters(trades: list[list]) -> list[list]:
    """Return one letter for each trade of the day. The machine takes the oldest first, and only so many."""
    waiting: list[list] = []
    sent = []
    for number, day in enumerate(days()):
        if datetime.combine(day, time(18, 40)) > NOW:
            break
        many = sum(arrived.date() == day for arrived, _ in trades) + round(number * 0.55)   # and more people want one each week
        waiting += [[datetime.combine(day, time(18, 40)) + timedelta(seconds=place), None] for place in range(many)]
        for place, letter in enumerate(waiting[:ENOUGH]):
            sent.append([letter[0], datetime.combine(day, time(18, 45)) + timedelta(seconds=20 * place)])
        waiting = waiting[ENOUGH:]
    return sent + waiting


def runs(trades: list[list], dice: random.Random) -> list[list]:
    """Return what the foreman wrote into his diary. A step that has not ended has no second time."""
    rows = []
    for number, day in enumerate(days()):
        clock = datetime.combine(day, time(17))
        if clock > NOW:
            break
        read = sum(arrived.date() == day for arrived, _ in trades)
        lengths = {"take in": 4, "exchange": 66 + dice.randrange(-6, 7), "tables": 12 + number * 1.2, "check": 3, "page": 5}
        for step, minutes in lengths.items():
            if day == HUNG and step == "tables":
                minutes = 251
            began, clock = clock, clock + timedelta(seconds=round(60 * minutes + dice.randrange(60)))
            kept = read if step in ("take in", "tables") else 0
            rows.append([day, step, began, clock, kept, "good"])
    return rows


def main() -> None:
    """Write the files."""
    MONTH.mkdir(exist_ok=True)
    trades = lines(random.Random(41))
    write("lines.csv", ["arrived_at", "branch"], trades)
    post = letters(trades)
    write("letters.csv", ["written_at", "sent_at"], post)
    write("runs.csv", ["evening", "step", "began_at", "ended_at", "lines", "result"], runs(trades, random.Random(42)))
    dice, disk, at, full = random.Random(43), [], datetime.combine(FIRST, time()), 71.0
    while at <= NOW:
        full = min(max(full + dice.uniform(-0.6, 0.62), 68), 83)
        disk.append([at, round(full, 1)])
        at += timedelta(minutes=30)
    write("disk.csv", ["seen_at", "per_cent"], disk)
    half = [[datetime.combine(day, time(hour, minute))] for day in days() for hour in range(OPEN, SHUT) for minute in (0, 30)]
    write("half_hours.csv", ["begins_at"], half)
    print(f"{len(days())} working days, {len(trades):,} trades, {len(post):,} letters. It is {NOW:%A, %d %B %Y, %H:%M}")


if __name__ == "__main__":
    main()
