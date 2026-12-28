"""A table made of files in a depot, and a stock book that says which files belong to it.

Each page of the book is a thing of its own: trades/book/000001.json, 000002.json, and so on. A page has a
list of ALL files that make up the table at that moment. Files and pages are never changed. A change is a new page.
"""

import json

from visitor import NameTaken, Visitor


class Conflict(Exception):
    """Somebody else has changed the very files that we wanted to change."""


class Table:
    def __init__(self, depot: Visitor, name: str) -> None:
        self.depot, self.name = depot, name

    def newest(self) -> int:
        """Return the number of the last page, or 0 if the book is empty."""
        pages = self.depot.names(f"{self.name}/book/")
        return int(pages[-1].split("/")[-1].removesuffix(".json")) if pages else 0

    def page(self, number: int) -> dict:
        return json.loads(self.depot.get(f"{self.name}/book/{number:06d}.json")) if number else {"files": []}

    def files(self, number: int | None = None) -> list[str]:
        """Which files belong to the table now, or did on an earlier page?"""
        return self.page(self.newest() if number is None else number)["files"]

    def write_page(self, after: int, files: list[str], why: str) -> int:
        """Write the page that comes after another one. If somebody else has just written it, NameTaken is raised."""
        page = {"page": after + 1, "why": why, "files": sorted(files)}
        self.depot.put(f"{self.name}/book/{after + 1:06d}.json", json.dumps(page, indent=1).encode(), only_if_free=True)
        return after + 1

    def change(self, add: list[str], remove: list[str], why: str) -> int:
        """Take files into the table, and others out of it, in one step. If somebody was faster, look again."""
        while True:
            last = self.newest()
            now = self.files(last)
            if not set(remove) <= set(now):
                raise Conflict(f"no longer in the table: {sorted(set(remove) - set(now))}")
            try:
                return self.write_page(last, [file for file in now if file not in remove] + add, why)
            except NameTaken:
                continue
