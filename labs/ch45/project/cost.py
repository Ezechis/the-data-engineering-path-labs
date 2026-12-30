"""What does the project cost in a month, and what would it cost if we rented it?

    python src/cost.py           say it
    python src/cost.py page      write it into docs/what-it-costs.md

What can be measured is measured. Every other number stands in rent/numbers.csv, with a word on where it comes from.
"""

import csv
import sys
from pathlib import Path
from typing import NamedTuple

PAGE = Path("docs/what-it-costs.md")
OUR_HOURS = "Our own hours"


class Row(NamedTuple):
    """One line of the page."""

    what: str
    how_much: str
    dollars: float


def numbers(path: str = "rent/numbers.csv") -> dict[str, float]:
    """Return the numbers by their names. One that nobody can explain is refused."""
    with open(path, encoding="utf-8", newline="") as file:
        lines = list(csv.DictReader(file))
    if unknown := [line["name"] for line in lines if not (line["where_from"] or "").strip()]:
        raise ValueError(f"where does this number come from? {', '.join(unknown)}")
    return {line["name"]: float(line["value"]) for line in lines}


def gigabytes(*folders: str) -> float:
    """How much lies in these folders?"""
    return sum(path.stat().st_size for folder in folders for path in Path(folder).rglob("*") if path.is_file()) / 1024**3


def month(number: dict[str, float], copy: float, tables: float, questions: int) -> list[Row]:
    """Return what a month would cost, line by line."""
    hours = number["evenings in a month"] * number["minutes for an evening"] / 60
    read = questions * max(tables, number["least for a question"])
    ours = number["hours that we look after it"]
    return [
        Row("Room for the second copy", f"{copy:.3f} GB", copy * number["a gigabyte for a month"]),
        Row("A computer for the evening", f"{hours:.1f} hours", hours * number["an hour of a computer"]),
        Row("A warehouse for the questions", f"{questions} questions, {read:.1f} GB read",
            max(read - number["free each month"], 0) / 1024 * number["a terabyte read"]),
        Row(OUR_HOURS, f"{ours:g} hours", ours * number["an hour of ours"] / number["a dollar"]),
    ]


def look_again(number: dict[str, float]) -> tuple[float, float]:
    """At how many gigabytes, and at how many minutes for an evening, would one rented thing cost as much as an hour of ours?"""
    an_hour = number["an hour of ours"] / number["a dollar"]
    return an_hour / number["a gigabyte for a month"], an_hour / number["an hour of a computer"] * 60 / number["evenings in a month"]


def written(rows: list[Row], number: dict[str, float]) -> str:
    """Return the page."""
    rented, together = sum(row.dollars for row in rows if row.what != OUR_HOURS), sum(row.dollars for row in rows)
    size, minutes = look_again(number)
    lines = ["| In a month | How much | If we rented it |", "| --- | --- | --- |"]
    lines += [f"| {row.what} | {row.how_much} | {row.dollars:,.2f} dollars |" for row in rows]
    lines += [f"| **Together** | | **{together:,.2f} dollars** |", "",
              f"What can be rented is {rented:,.2f} dollars of it. That is {100 * rented / together:.0f} in a hundred. The rest is people.", "",
              f"**Look again** when the second copy reaches {size:,.0f} gigabytes, or when an evening takes {minutes:.0f} minutes. "
              "From there on, one rented thing costs as much as an hour of ours."]
    return "\n".join(lines) + "\n"


def main() -> None:
    """Measure, multiply, and say it."""
    number = numbers()
    questions = len(list(Path("reports").glob("*.sql"))) * round(number["evenings in a month"])
    page = written(month(number, gigabytes("raw", "lake"), gigabytes("work"), questions), number)
    if sys.argv[1:] == ["page"]:
        PAGE.write_text("# What a month costs\n\n`python src/cost.py page` writes this page. The numbers behind it stand in `rent/numbers.csv`.\n\n" + page,
                        encoding="utf-8", newline="\n")
        print(f"{PAGE} is written")
    else:
        print(page, end="")


if __name__ == "__main__":
    main()
