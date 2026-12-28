"""Save the same 200 changes one by one, and then all together.

    python3 commits.py           counts the trips to the disk
    python3 commits.py --time    measures them as well
"""

import os
import sys
import time
from pathlib import Path

from book import Book
from changes import changes

PATH = Path("work/commits.book")


def save(groups: list[list[tuple[str, str]]]) -> tuple[int, float]:
    """Save each group with one put. Return how often the disk was asked, and the seconds."""
    PATH.unlink(missing_ok=True)
    book, trips, real = Book(PATH), 0, os.fsync

    def counted(number: int) -> None:
        nonlocal trips
        trips += 1
        real(number)

    os.fsync = counted
    started = time.perf_counter()
    for group in groups:
        book.put(*group)
    seconds = time.perf_counter() - started
    os.fsync = real
    book.close()
    return trips, seconds


if __name__ == "__main__":
    PATH.parent.mkdir(exist_ok=True)
    many = changes(200)
    for words, groups in {"one by one": [[change] for change in many], "all together": [many]}.items():
        trips, seconds = save(groups)
        measured = f", {seconds:6.3f} seconds" if "--time" in sys.argv else ""
        print(f"{words:<13} {trips:>4} trips to the disk{measured}, {PATH.stat().st_size:,} bytes")
