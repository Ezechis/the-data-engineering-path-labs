"""A Bloom filter for each sorted book: a few bits that say "certainly not here" or "perhaps"."""

import zlib

from changes import changes
from sorted_books import FOLDER, SortedBooks, read_book

BITS_FOR_EACH, QUESTIONS = 10, 7


class Filter:
    """Ten bits for each key. Each key sets seven of them."""

    def __init__(self, keys: list[str]):
        self.size = len(keys) * BITS_FOR_EACH
        self.bits = 0
        for key in keys:
            for place in self._places(key):
                self.bits |= 1 << place

    def _places(self, key: str) -> list[int]:
        return [zlib.crc32(f"{number}:{key}".encode()) % self.size for number in range(QUESTIONS)]

    def perhaps(self, key: str) -> bool:
        """Return False if the key is certainly not here."""
        return all(self.bits >> place & 1 for place in self._places(key))


if __name__ == "__main__":
    for old in FOLDER.glob("*.txt"):
        old.unlink()
    store = SortedBooks(FOLDER)
    for change in changes():
        store.put(*change)
    filters = [Filter([key for key, _ in read_book(path)]) for path, _ in store.books]
    strangers = [f"{number:07}" for number in range(5_001, 6_001)]
    print(f"{len(filters)} books of {store.holds:,} clients, and {filters[0].size // 8:,} bytes of bits for each book")
    print("a client who is in a book is told so:",
          all(one.perhaps(key) for (path, _), one in zip(store.books, filters) for key, _ in read_book(path)))
    without = len(strangers) * len(filters)
    opened = sum(one.perhaps(key) for key in strangers for one in filters)
    print(f"1,000 clients who do not exist: {without:,} books opened without the bits, {opened:,} with them")
