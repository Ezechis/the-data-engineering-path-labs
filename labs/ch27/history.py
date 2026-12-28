"""Show every balance that a client has had. The book still knows them, until somebody tidies up.

    python3 history.py 0001329
"""

import sys
from pathlib import Path

from book import Book, read_line
from changes import changes

PATH = Path("work/history.book")

if __name__ == "__main__":
    PATH.parent.mkdir(exist_ok=True)
    PATH.unlink(missing_ok=True)
    book = Book(PATH)
    book.put(*changes())
    client_no = sys.argv[1]
    lines = [read_line(line) for line in PATH.read_bytes().splitlines(keepends=True)]
    print("in the book:  ", *[value for key, value in lines if key == client_no])
    book.tidy()
    lines = [read_line(line) for line in PATH.read_bytes().splitlines(keepends=True)]
    print("after tidying:", *[value for key, value in lines if key == client_no])
    book.close()
