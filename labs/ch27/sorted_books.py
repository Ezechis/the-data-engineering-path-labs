"""The second way: collect changes in memory, and write them out in order, book after book."""

import heapq
from pathlib import Path

from changes import changes

FOLDER = Path("work/sorted")
EVERY = 50              # one tab for every 50 lines


def write_book(path: Path, lines) -> list[tuple[str, int]]:
    """Write (key, value) pairs that are already in order. Return the few tabs of this book."""
    tabs, place = [], 0
    with open(path, "wb") as file:
        for number, (key, value) in enumerate(lines):
            if number % EVERY == 0:
                tabs.append((key, place))
            place += file.write(f"{key}\t{value}\n".encode())
    return tabs


def read_book(path: Path):
    """Yield the (key, value) pairs of a book, in order."""
    for line in path.read_text(encoding="utf-8").splitlines():
        yield tuple(line.split("\t"))


class SortedBooks:
    """A little memory, and books that are never changed once they are written."""

    def __init__(self, folder: Path, holds: int = 1_000):
        self.folder, self.holds = folder, holds
        self.memory, self.books = {}, []            # the newest book is the last one
        self.written = 0
        folder.mkdir(parents=True, exist_ok=True)

    def put(self, key: str, value: str) -> None:
        """Save one change. (The diary that keeps the memory safe is left out here.)"""
        self.memory[key] = value
        if len(self.memory) == self.holds:
            self._add_book(sorted(self.memory.items()), len(self.books))
            self.memory = {}

    def _add_book(self, lines, number: int) -> None:
        path = self.folder / f"book-{number:03}.txt"
        self.books = self.books[:number] + [(path, write_book(path, lines))]
        self.written += path.stat().st_size

    def get(self, key: str) -> tuple[str | None, int]:
        """Return the value, and how many books had to be opened. The newest book is asked first."""
        if key in self.memory:
            return self.memory[key], 0
        for opened, (path, tabs) in enumerate(reversed(self.books), start=1):
            begin = max((place for first, place in tabs if first <= key), default=None)
            if begin is None:
                continue
            with open(path, "rb") as file:
                file.seek(begin)
                for _ in range(EVERY):
                    found, _, value = file.readline().decode().rstrip("\n").partition("\t")
                    if found == key:
                        return value, opened
        return None, len(self.books)

    def merge(self) -> None:
        """Make one book out of all of them. Of each key, only the newest line is kept."""
        def with_age(age, path):
            return ((key, -age, value) for key, value in read_book(path))

        def newest(lines):
            last = None
            for key, _, value in lines:
                if key != last:
                    yield key, value
                last = key

        together = heapq.merge(*(with_age(age, path) for age, (path, _) in enumerate(self.books)))
        path = self.folder / "merged.txt"
        tabs = write_book(path, newest(together))
        self.written += path.stat().st_size
        for old, _ in self.books:
            old.unlink()
        self.books = [(path, tabs)]


def summary(words: str, store: SortedBooks, keys: list[str]) -> None:
    """Print how many books there are, and how many must be opened to find a key."""
    opened = sum(store.get(key)[1] for key in keys) / len(keys)
    size = sum(path.stat().st_size for path, _ in store.books)
    print(f"{words:<8} {len(store.books):>3} books, {size:>7,} bytes, {opened:>4.1f} opened to find one client")


if __name__ == "__main__":
    for old in FOLDER.glob("*.txt"):
        old.unlink()
    store, truth = SortedBooks(FOLDER), dict(changes())
    for change in changes():
        store.put(*change)
    keys = sorted(truth)[::10]
    print("every balance is right:", all(store.get(key)[0] == truth[key] for key in keys))
    summary("before:", store, keys)
    store.merge()
    summary("after:", store, keys)
    print("every balance is right:", all(store.get(key)[0] == truth[key] for key in keys))
