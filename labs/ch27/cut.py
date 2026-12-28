"""Cut a book off at every byte, open it, and compare it with what had been saved by then.

    python3 cut.py               with the check numbers
    python3 cut.py --no-check    with a reader that believes every line
"""

import sys
from decimal import Decimal
from pathlib import Path

import book as storage
from changes import changes

PATH = Path("work/cut.book")


def believe(line: bytes) -> tuple[str, str] | None:
    """Read a line without looking at the check number, and take what there is."""
    parts = line.decode(errors="replace").rstrip("\n").split("\t")
    return (parts[1], parts[2]) if len(parts) == 3 and parts[2] else None


def everything_after(cut_off: bytes) -> dict[str, Decimal]:
    """Open a book that ends here, and return all the balances in it."""
    PATH.parent.mkdir(exist_ok=True)
    PATH.write_bytes(cut_off)
    book = storage.Book(PATH)
    found = {key: Decimal(book.get(key)) for key in book.tabs}
    book.close()
    return found


def cut_everywhere(saved: list[tuple[str, str]]) -> tuple[int, int]:
    """Return the number of cuts, and how many of them gave something that was never the truth."""
    truth = [{key: Decimal(value) for key, value in dict(saved[:many]).items()} for many in range(len(saved) + 1)]
    whole = b"".join(storage.line_for(*change) for change in saved)
    wrong = sum(everything_after(whole[:cut]) not in truth for cut in range(len(whole) + 1))
    return len(whole) + 1, wrong


if __name__ == "__main__":
    if "--no-check" in sys.argv:
        storage.read_line = believe
    five_clients = [(f"{int(client_no) % 5:07}", balance) for client_no, balance in changes(20)]
    cuts, wrong = cut_everywhere(five_clients)
    print(f"{cuts} cuts, {wrong} of them with an amount that was wrong")
