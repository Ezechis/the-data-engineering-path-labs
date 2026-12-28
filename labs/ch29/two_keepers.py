"""Two people change the same table at the same moment.

    python3 two_keepers.py                       a page is written only if its number is free
    python3 two_keepers.py --without-asking      and if nobody looks whether it is?
"""

import sys

from stock_book import Table
from visitor import NameTaken, Visitor


class Careless(Visitor):
    """Puts a thing down in any case, whatever lies there already."""

    def put(self, name: str, body: bytes, only_if_free: bool = False) -> None:
        super().put(name, body)


if __name__ == "__main__":
    careless = sys.argv[1:] == ["--without-asking"]
    depot = (Careless if careless else Visitor)("naija")
    table = Table(depot, "careless" if careless else "careful")
    table.write_page(0, ["january", "february"], "the beginning")

    # Ada brings March and Tunde brings April. Both have the book open at page 1.
    ada, tunde = table.files(1) + ["march"], table.files(1) + ["april"]
    print("Ada writes page", table.write_page(1, ada, "Ada brings March"))
    try:
        print("Tunde writes page", table.write_page(1, tunde, "Tunde brings April"))
    except NameTaken as taken:
        print("Tunde is refused:", taken, "is there already")
        last = table.newest()
        print("Tunde reads page", last, "and writes page", table.write_page(last, table.files(last) + ["april"], "Tunde brings April"))
    print("in the table now:", ", ".join(table.files()))
