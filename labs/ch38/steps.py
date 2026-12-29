"""The steps of one evening. Each is started on its own, and its exit code says how it went.

    python steps.py prices 2027-01-25       fetch the exchange's closing prices of that day
    python steps.py values 2027-01-25       what is everybody's account worth?
    python steps.py values                  the same for today, with the newest prices that are there

    0   done
    3   it is not there yet: look again later
    75  busy: try again soon
    1   it is no good, and trying again will not help
"""

import csv
import shutil
import sys
from datetime import date
from decimal import Decimal
from pathlib import Path

import door
import town

HERE = Path(__file__).resolve().parent
COME_IN, WORK, POST = Path("in"), Path("work"), Path("post.csv")
MOST = Decimal("0.10")                          # the exchange lets no share move further in one day


class NotYet(Exception):
    """What this step needs is not there, and may still come."""


def read(place: Path) -> list[dict]:
    """Read a table."""
    with open(place, encoding="utf-8", newline="") as file:
        return list(csv.DictReader(file))


def write(place: Path, text: str) -> None:
    """Write a file. It gets its name when it is complete."""
    place.parent.mkdir(exist_ok=True)
    part = place.with_name(place.name + ".part")
    part.write_text(text, encoding="utf-8", newline="\n")
    part.replace(place)


def price_list(evening: date | None) -> Path:
    """Return the list of an evening. Without an evening, the newest that is there."""
    lists = sorted(COME_IN.glob("closing-*.csv"))
    if evening:
        lists = [place for place in lists if place.stem == f"closing-{evening}"]
    if not lists:
        raise ValueError(f"there is no list of prices for {evening}")
    return lists[-1]


def prices(day: date, evening: date | None) -> str:
    """Fetch the closing prices, when they are complete."""
    name, there = f"closing-{day}.csv", door.look()
    if f"{name}.done" not in there:
        raise NotYet(f"{name} is there, and not complete" if name in there else f"{name} is not there yet")
    town.wait(3)
    write(COME_IN / name, there[name])
    return f"{len(there[name].splitlines()) - 1} prices"


def holdings(day: date, evening: date | None) -> str:
    """Ask the office who holds how much on that evening."""
    held = {(line["client_no"], line["client"], line["symbol"]): int(line["quantity"]) for line in read(HERE / "office" / "holdings.csv")}
    for line in read(HERE / "office" / "trades.csv"):
        if line["trade_date"] <= str(day):
            key = next(key for key in held if (key[0], key[2]) == (line["client_no"], line["symbol"]))
            held[key] += int(line["quantity"]) * (1 if line["side"] == "BUY" else -1)
    town.wait(2)
    write(WORK / f"holdings-{day}.csv", "client_no,client,symbol,quantity\n" + "".join(f"{','.join(key)},{many}\n" for key, many in held.items()))
    return f"{len({key[0] for key in held})} clients"


def check(day: date, evening: date | None) -> str:
    """Does any price look impossible beside the one of the evening before?"""
    town.wait(1)
    today = price_list(evening)
    before = [place for place in sorted(COME_IN.glob("closing-*.csv")) if place < today]
    old = {line["symbol"]: Decimal(line["close"]) for line in read(before[-1])} if before else {}
    for line in read(today):
        price, last = Decimal(line["close"]), old.get(line["symbol"])
        if last and abs(price / last - 1) > MOST:
            raise ValueError(f"{line['symbol']} went from {last} to {price} in one day. That cannot be")
    return "every price can be true"


def values(day: date, evening: date | None) -> str:
    """What is everybody's account worth?"""
    town.wait(8)
    price = {line["symbol"]: Decimal(line["close"]) for line in read(price_list(evening))}
    worth = {}
    for line in read(WORK / f"holdings-{day}.csv"):
        key = (line["client_no"], line["client"])
        worth[key] = worth.get(key, 0) + int(line["quantity"]) * price[line["symbol"]]
    write(WORK / f"values-{day}.csv", "client_no,client,naira\n" + "".join(f"{','.join(key)},{naira}\n" for key, naira in worth.items()))
    return f"{len(worth)} accounts, ₦{sum(worth.values()):,}"


def letters(day: date, evening: date | None) -> str:
    """Send each client a letter. What is in post.csv has gone, and nobody gets it back."""
    sent = {(line["evening"], line["client_no"]) for line in read(POST)} if POST.exists() else set()
    count = 0
    for line in read(WORK / f"values-{day}.csv"):
        if (str(day), line["client_no"]) in sent:
            continue
        town.wait(1)
        new = not POST.exists()
        with open(POST, "a", encoding="utf-8", newline="\n") as file:
            file.write(("sent_at,evening,client_no,client,naira\n" if new else "")
                       + f"{town.now():%Y-%m-%d %H:%M},{day},{line['client_no']},{line['client']},{line['naira']}\n")
        count += 1
    return f"{count} letters"


def report(day: date, evening: date | None) -> str:
    """The page for the head of sales."""
    town.wait(2)
    total = sum(Decimal(line["naira"]) for line in read(WORK / f"values-{day}.csv"))
    write(WORK / f"report-{day}.txt", f"On {day:%A %d %B}, our clients' shares were worth ₦{total:,}.\n")
    return "the page for the head of sales"


def second_copy(day: date, evening: date | None) -> str:
    """Take a copy of everything into another place."""
    town.wait(10)
    shutil.copytree(COME_IN, "second_copy", dirs_exist_ok=True)
    return f"{len(list(Path('second_copy').iterdir()))} files are in two places"


def close(day: date, evening: date | None) -> str:
    """Tell everybody that this evening is complete."""
    write(WORK / f"{day}.done", "")
    return "the evening is complete"


STEPS = (prices, holdings, check, values, letters, report, second_copy, close)


def main(words: list[str]) -> int:
    """Do one step, and return the exit code."""
    known = {step.__name__: step for step in STEPS}
    if len(words) not in (1, 2) or words[0] not in known:
        print(__doc__, file=sys.stderr)
        return 2
    evening = date.fromisoformat(words[1]) if len(words) == 2 else None
    try:
        print(known[words[0]](evening or town.now().date(), evening))
    except NotYet as problem:
        print(problem)
        return 3
    except door.Busy as problem:
        print(problem)
        return 75
    except (ValueError, OSError) as problem:
        print(problem)
        return 1
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main(sys.argv[1:]))
