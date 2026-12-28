"""Pack columns by hand, in four ways. The tests unpack them again."""

import csv
from datetime import date
from itertools import groupby

import bits


def as_list(values: list[str]) -> tuple[list[str], bytes, int, int]:
    """A list of the different values, and then only their places in the list."""
    names = sorted(set(values))
    places = {name: place for place, name in enumerate(names)}
    return names, *bits.pack([places[value] for value in values])


def as_runs(values: list[str]) -> list[tuple[str, int]]:
    """Each value once, and how many times it stands there one after another."""
    return [(value, sum(1 for _ in same)) for value, same in groupby(values)]


def as_small_numbers(numbers: list[int]) -> tuple[int, bytes, int, int]:
    """The smallest number, and how far each one is above it."""
    smallest = min(numbers)
    return smallest, *bits.pack([number - smallest for number in numbers])


def as_steps(numbers: list[int]) -> tuple[int, int, bytes, int, int]:
    """The first number, and how far it is from each one to the next."""
    return numbers[0], *as_small_numbers([after - before for before, after in zip(numbers, numbers[1:])])


def as_number(text: str) -> int:
    """Return a value as a whole number: a day, a second, or an amount in kobo."""
    if text.count("-") == 2:
        return date.fromisoformat(text).toordinal()
    if ":" in text:
        hours, minutes, seconds = map(int, text.split(":"))
        return hours * 3600 + minutes * 60 + seconds
    return int(text.replace(".", ""))


def sizes(values: list[str], is_number: bool) -> list[int]:
    """Return the bytes as text, as a list, as runs and, for numbers, as small numbers and as steps."""
    names, packed, _, _ = as_list(values)
    found = [sum(len(value) + 1 for value in values),
             sum(len(name) + 1 for name in names) + len(packed),
             sum(len(value) + 4 for value, _ in as_runs(values))]
    if is_number:
        numbers = [as_number(value) for value in values]
        found += [8 + len(as_small_numbers(numbers)[1]), 16 + len(as_steps(numbers)[2])]
    return found


if __name__ == "__main__":
    with open("work/trades.csv", encoding="utf-8", newline="") as file:
        names, *rows = csv.reader(file)
    print(f"{'kilobytes':<11}{'as text':>9}{'a list':>9}{'runs':>9}{'numbers':>9}{'steps':>9}")
    for name, values in zip(names, zip(*rows)):
        found = sizes(list(values), name not in ("symbol", "side", "broker", "remark"))
        print(f"{name:<11}" + "".join(f"{size / 1000:>8,.1f}{'*' if size == min(found) else ' '}" for size in found).rstrip())
