"""Ask the bank to pay a client. The line to the bank is bad today.

    python pay.py 0004127 49000                    asks again when no answer comes
    python pay.py 0004127 49000 --number P-88      the same, and the payment has a number

The bank does what it is asked, and writes it down in bank.duckdb. But its first two answers get lost on the way.
"""

import argparse
import sys

import duckdb

TRIES = 3
BOOK = "CREATE TABLE IF NOT EXISTS payments (number VARCHAR UNIQUE, client_no VARCHAR NOT NULL, naira INTEGER NOT NULL)"


class Bank:
    """The bank, at the other end of a bad line."""

    def __init__(self, book, answers_lost: int = 2):
        self.book, self.answers_lost = book, answers_lost
        book.execute(BOOK)

    def pay(self, client_no: str, naira: int, number: str | None) -> str:
        """Pay, and say so. Somebody who listens may never hear it."""
        done = number and self.book.execute("SELECT count(*) FROM payments WHERE number = $1", [number]).fetchone()[0]
        if not done:
            self.book.execute("INSERT INTO payments VALUES ($1, $2, $3)", [number, client_no, naira])
        if self.answers_lost:
            self.answers_lost -= 1
            raise ConnectionError("no answer")
        return f"{number} was paid already" if done else "paid"


def ask(bank: Bank, client_no: str, naira: int, number: str | None = None) -> str:
    """Ask until there is an answer."""
    for attempt in range(1, TRIES + 1):
        try:
            return f"{attempt}. {bank.pay(client_no, naira, number)}"
        except ConnectionError as problem:
            print(f"{attempt}. {problem}")
    raise ConnectionError(f"no answer after {TRIES} tries")


def main() -> int:
    """Ask, and then look into the bank's book, which we could not do in real life."""
    parser = argparse.ArgumentParser(prog="pay")
    parser.add_argument("client_no")
    parser.add_argument("naira", type=int)
    parser.add_argument("--number")
    options = parser.parse_args()
    with duckdb.connect("bank.duckdb") as book:
        print(ask(Bank(book), options.client_no, options.naira, options.number))
        paid = book.execute("SELECT sum(naira) FROM payments WHERE client_no = $1", [options.client_no]).fetchone()[0]
        print(f"In the bank's book, {options.client_no} has got {paid:,} naira")
    return 0


if __name__ == "__main__":
    sys.exit(main())
