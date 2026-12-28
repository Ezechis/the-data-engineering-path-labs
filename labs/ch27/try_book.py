"""Use the book of book.py: save a few changes, find one, lose the light, and tidy up."""

from pathlib import Path

from book import Book

PATH = Path("work/try.book")


def show(words: str, book: Book) -> None:
    """Say how large the book is, and how many tabs it has."""
    print(f"{words:<38} {PATH.stat().st_size:>7,} bytes, {len(book.tabs):>5,} tabs")


if __name__ == "__main__":
    PATH.parent.mkdir(exist_ok=True)
    PATH.unlink(missing_ok=True)
    book = Book(PATH)
    book.put(("0004127", "82000.00"))
    book.put(("0000815", "19500.50"))
    book.put(("0004127", "150000.00"))
    show("three changes:", book)
    print(PATH.read_text(encoding="utf-8"), end="")
    print("the tabs:", book.tabs)
    print("0004127 has", book.get("0004127"))

    book.close()
    with open(PATH, "r+b") as file:
        file.truncate(PATH.stat().st_size - 6)
    print("\nThe light goes, and the last six bytes are missing. The last line is now")
    print(PATH.read_text(encoding="utf-8").splitlines()[-1])
    book = Book(PATH)
    show("opened again:", book)
    print("0004127 has", book.get("0004127"))
    book.close()
