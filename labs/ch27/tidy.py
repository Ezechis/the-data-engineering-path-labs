"""Tidy up a book in which 20,000 changes of 2,000 clients have been written."""

from pathlib import Path

from book import Book
from changes import changes

PATH = Path("work/tidy.book")


def everything(book: Book) -> dict[str, str]:
    """Return what the book says about each key."""
    return {key: book.get(key) for key in book.tabs}


if __name__ == "__main__":
    PATH.parent.mkdir(exist_ok=True)
    PATH.unlink(missing_ok=True)
    book = Book(PATH)
    book.put(*changes())
    before = everything(book)
    print(f"before: {PATH.stat().st_size:>7,} bytes for {len(before):,} clients")
    book.tidy()
    print(f"after:  {PATH.stat().st_size:>7,} bytes for {len(book.tabs):,} clients")
    print("every balance is the same:", everything(book) == before)
    book.close()
