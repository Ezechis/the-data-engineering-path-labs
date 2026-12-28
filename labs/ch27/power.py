"""Kill a program again and again while it is saving, and see whether anything is lost that it had confirmed."""

import random
import subprocess
import sys
import time
from pathlib import Path

from book import Book

PATH = Path("work/power.book")
TIMES = 5


def save_without_end() -> None:
    """Save one number after the other, and say each time that it is saved."""
    book = Book(PATH)
    for number in range(int(book.get("0000001") or 0) + 1, 1_000_000):
        book.put(("0000001", str(number)))
        print(number, flush=True)


def lost_after_a_kill(seconds: float) -> int:
    """Start the program, kill it after a while, and return how many confirmed changes are missing."""
    worker = subprocess.Popen([sys.executable, __file__, "--save"], stdout=subprocess.PIPE, text=True)
    confirmed = int(worker.stdout.readline())       # wait until it has begun
    time.sleep(seconds)
    worker.kill()
    confirmed = max([confirmed, *map(int, worker.communicate()[0].split())])
    book = Book(PATH)
    found = int(book.get("0000001"))
    book.close()
    return max(0, confirmed - found)


if __name__ == "__main__":
    if "--save" in sys.argv:
        save_without_end()
    PATH.parent.mkdir(exist_ok=True)
    PATH.unlink(missing_ok=True)
    chance = random.Random(27)
    lost = sum(lost_after_a_kill(chance.random()) for _ in range(TIMES))
    print(f"killed {TIMES} times while it was saving, {lost} confirmed changes lost")
