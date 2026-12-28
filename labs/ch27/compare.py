"""Save the same 20,000 changes in four ways, and compare what each of them costs."""

from pathlib import Path

from book import Book, line_for
from changes import changes
from pages import PAGE, Pages
from sorted_books import SortedBooks
from whole_file import as_text

WORK = Path("work/compare")
TOGETHER = 1_000                # so many changes go to the disk at a time


def new_folder(name: str) -> Path:
    """Return an empty folder."""
    folder = WORK / name
    folder.mkdir(parents=True, exist_ok=True)
    for old in folder.iterdir():
        old.unlink()
    return folder


def row(way: str, written: int, kept: int, tabs: int, look: str) -> None:
    """Print one line of the table."""
    print(f"{way:<22}{written:>13,}{kept:>11,}{tabs:>9,}   {look}")


if __name__ == "__main__":
    all_changes, truth = changes(), dict(changes())
    groups = [all_changes[at:at + TOGETHER] for at in range(0, len(all_changes), TOGETHER)]
    print(f"{'':<22}{'written':>13}{'kept':>11}{'tabs':>9}   to find one client")

    whole = len(as_text(truth).encode())
    row("the whole file", whole * len(all_changes), whole, 0, "read everything")

    book = Book(new_folder("book") / "a.book")
    for group in groups:
        book.put(*group)
    row("a book with tabs", book.path.stat().st_size, book.path.stat().st_size, len(book.tabs), "1 line")
    assert all(book.get(key) == value for key, value in truth.items())
    book.close()

    store = SortedBooks(new_folder("sorted"))
    for change in all_changes:
        store.put(*change)
    diary = sum(len(line_for(*change)) for change in all_changes)
    look = f"up to {len(store.books)} books"
    store.merge()
    row("sorted books, merged", store.written + diary, sum(path.stat().st_size for path, _ in store.books),
        sum(len(tabs) for _, tabs in store.books), f"1 book ({look} before)")

    pages = Pages(new_folder("pages") / "a.pages")
    for group in groups:
        pages.put(*group)
        pages.checkpoint()
    size = pages.path.stat().st_size
    row("pages and a diary", pages.written, size, size // PAGE, "1 page")
    assert all(pages.get(key) == value for key, value in truth.items())
