"""What would the same month cost by the grid, by the generator and by contract?

    python three_ways.py                     April as it was, and April without the first page on the wall
    python three_ways.py --sleep 600         the warehouse goes to sleep after ten minutes, and not after one
"""

import argparse
import csv
from datetime import datetime, timedelta
from typing import NamedTuple


class Question(NamedTuple):
    """One question that somebody asked."""
    moment: datetime
    who: str
    seconds: float
    gigabytes: float


def read_month(path: str = "in/april.csv") -> list[Question]:
    """Return all questions of a month, in the order in which they were asked."""
    with open(path, encoding="utf-8", newline="") as file:
        return [Question(datetime.fromisoformat(line["moment"]), line["who"], float(line["seconds"]), float(line["gigabytes"]))
                for line in csv.DictReader(file)]


def read_prices(path: str = "prices.csv") -> dict[str, float]:
    """Return the prices by their names."""
    with open(path, encoding="utf-8", newline="") as file:
        return {line["name"]: float(line["value"]) for line in csv.DictReader(file)}


def by_reading(month: list[Question], price: dict[str, float]) -> float:
    """The grid. One pays for each gigabyte that is read, and nothing when nobody asks."""
    read = sum(max(question.gigabytes, price["least for a question"]) for question in month)
    return max(read - price["free each month"], 0) / 1024 * price["a terabyte read"]


def hours_running(month: list[Question], sleep: int, least: float = 60) -> float:
    """How long is the warehouse awake? It wakes for a question, and goes to sleep when nobody has asked for `sleep` seconds."""
    awake, begun, until = 0.0, datetime.min, datetime.min
    for question in month:
        end = question.moment + timedelta(seconds=question.seconds + sleep)
        if question.moment > until:                                   # it was asleep, so this is a new start
            awake += max((until - begun).total_seconds(), least) if begun > datetime.min else 0
            begun, until = question.moment, end
        until = max(until, end)
    return (awake + max((until - begun).total_seconds(), least)) / 3600 if month else 0.0


def by_running(month: list[Question], price: dict[str, float], sleep: int = 60) -> float:
    """The generator. One pays for each second that it runs, busy or not."""
    return hours_running(month, sleep, price["least for a start"]) * price["an hour of running"]


def without_the_first_wall(month: list[Question]) -> list[Question]:
    """The month as it would have been if the page had been right from the beginning."""
    return [question for question in month if not (question.who == "the wall" and question.gigabytes > 1)]


def main() -> None:
    """Print both months, priced in three ways."""
    ask = argparse.ArgumentParser()
    ask.add_argument("--sleep", type=int, default=60, help="seconds without a question until the warehouse goes to sleep")
    sleep, price, april = ask.parse_args().sleep, read_prices(), read_month()
    months = {"April, as it was": april, "without the first wall": without_the_first_wall(april)}
    print(f"{'':<34}" + "".join(f"{name:>24}" for name in months))
    print(f"{'questions':<34}" + "".join(f"{len(month):>24,}" for month in months.values()))
    print(f"{'gigabytes read':<34}" + "".join(f"{sum(q.gigabytes for q in month):>24,.0f}" for month in months.values()))
    print(f"{'hours awake':<34}" + "".join(f"{hours_running(month, sleep):>24,.0f}" for month in months.values()))
    ways = {"the grid: by what is read": lambda month: by_reading(month, price),
            "the generator: by the hours awake": lambda month: by_running(month, price, sleep),
            "the contract: by the month": lambda month: price["the contract"]}
    for name, way in ways.items():
        print(f"{name:<34}" + "".join(f"{way(month):>16,.2f} dollars" for month in months.values()))


if __name__ == "__main__":
    main()
