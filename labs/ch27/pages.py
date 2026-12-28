"""The third way: pages of 4,096 bytes, changed in place, with a diary beside them."""

import os
from pathlib import Path

from book import line_for, read_line
from changes import changes

PAGE = 4_096


class Pages:
    """Every key has its page. A change goes into the diary first, and into its page later."""

    def __init__(self, path: Path, per_page: int = 100):
        self.path, self.diary = path, path.with_suffix(".diary")
        self.per_page, self.changed = per_page, {}      # changed: pages in memory that are newer than the disk
        self.written = 0
        for file in (self.path, self.diary):
            file.touch()

    def _page_of(self, key: str) -> int:
        return int(key) // self.per_page

    def _read(self, number: int) -> dict[str, str]:
        if number in self.changed:
            return self.changed[number]
        with open(self.path, "rb") as file:
            file.seek(number * PAGE)
            lines = file.read(PAGE).rstrip(b"\0").splitlines(keepends=True)
        return dict(filter(None, map(read_line, lines)))        # a line that is not whole is left out

    def put(self, *many: tuple[str, str]) -> None:
        """Save changes: into the diary and onto the disk, and then into the pages in memory."""
        # The first time that a page is changed, the diary gets the whole page as it was.
        first_time = {self._page_of(key) for key, _ in many} - set(self.changed)
        before = [line for number in sorted(first_time) for line in self._read(number).items()]
        with open(self.diary, "ab") as diary:
            self.written += diary.write(b"".join(line_for(*line) for line in [*before, *many]))
            diary.flush()
            os.fsync(diary.fileno())
        self._into_pages(many)

    def _into_pages(self, lines) -> None:
        for key, value in lines:
            number = self._page_of(key)
            self.changed[number] = self._read(number) | {key: value}

    def get(self, key: str) -> str | None:
        """Look into one page."""
        return self._read(self._page_of(key)).get(key)

    def checkpoint(self, light_goes_after: int | None = None) -> None:
        """Write the changed pages to their places. After that, the diary is not needed any more."""
        with open(self.path, "r+b") as file:
            for number, page in sorted(self.changed.items()):
                file.seek(number * PAGE)
                text = b"".join(line_for(*line) for line in sorted(page.items())).ljust(PAGE, b"\0")
                self.written += file.write(text[:light_goes_after])
                if light_goes_after is not None:
                    return
            file.flush()
            os.fsync(file.fileno())
        self.changed = {}
        self.diary.write_bytes(b"")

    def recover(self) -> None:
        """After an accident: do everything that is in the diary once more."""
        self._into_pages(filter(None, map(read_line, self.diary.read_bytes().splitlines(keepends=True))))


def what_is_there(pages: Pages) -> tuple[str, str]:
    """Return how many of the 200 clients can be read, and what client 0000099 has."""
    found = [pages.get(f"{number:07}") for number in range(1, 201)]
    return f"{200 - found.count(None)} clients,", f"and 0000099 has {found[98]}"


if __name__ == "__main__":
    PATH = Path("work/clients.pages")
    PATH.parent.mkdir(exist_ok=True)
    PATH.unlink(missing_ok=True)
    PATH.with_suffix(".diary").unlink(missing_ok=True)
    pages = Pages(PATH)
    pages.put(*[(f"{number:07}", "100.00") for number in range(1, 201)])
    pages.checkpoint()
    print(f"200 clients: {PATH.stat().st_size:,} bytes in pages, {pages.diary.stat().st_size} in the diary")
    pages.put(("0000001", "1200.00"))
    pages.put(("0000099", "1200.00"))
    print(f"2 changes:   {PATH.stat().st_size:,} bytes in pages, {pages.diary.stat().st_size:,} in the diary")

    pages.checkpoint(light_goes_after=1_000)        # the light goes in the middle of a page
    pages = Pages(PATH)
    print("\nThe light goes while a page is written.")
    print("In the pages:         ", *what_is_there(pages))
    pages.recover()
    print("With the diary again: ", *what_is_there(pages))
