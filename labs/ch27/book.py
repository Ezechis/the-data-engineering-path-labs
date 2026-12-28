"""A small storage engine: every change is written at the end, and paper tabs say where to look."""

import os
import zlib
from pathlib import Path


def line_for(key: str, value: str) -> bytes:
    """Return the line for one change, with a check number in front."""
    text = f"{key}\t{value}"
    return f"{zlib.crc32(text.encode()):08x}\t{text}\n".encode()


def read_line(line: bytes) -> tuple[str, str] | None:
    """Return (key, value), or None if the line is not whole."""
    parts = line.decode(errors="replace").rstrip("\n").split("\t")
    if len(parts) != 3 or line != line_for(*parts[1:]):
        return None
    return parts[1], parts[2]


class Book:
    """The file, and a tab for each key: the place where its last line begins."""

    def __init__(self, path: str | Path):
        self.path, self.tabs = Path(path), {}
        self.path.touch()
        good = 0
        with open(self.path, "rb") as file:
            for line in file:
                change = read_line(line)
                if change is None:          # the light went here
                    break
                self.tabs[change[0]] = good
                good += len(line)
        self.file = open(self.path, "r+b")
        self.file.truncate(good)            # nobody was ever told that this was saved
        self.file.seek(good)

    def put(self, *changes: tuple[str, str]) -> None:
        """Save changes, each of them (key, value). When this returns, they are on the disk."""
        for key, value in changes:
            self.tabs[key] = self.file.tell()
            self.file.write(line_for(key, value))
        self.file.flush()                   # out of the program
        os.fsync(self.file.fileno())        # out of the operating system

    def get(self, key: str) -> str | None:
        """Return the last value of a key."""
        if key not in self.tabs:
            return None
        with open(self.path, "rb") as file:
            file.seek(self.tabs[key])
            return read_line(file.readline())[1]

    def tidy(self) -> None:
        """Write a new book with only the last line of each key, and put it in the place of the old one."""
        new = self.path.with_suffix(".part")
        with open(new, "wb") as file:
            for key in sorted(self.tabs):
                file.write(line_for(key, self.get(key)))
            file.flush()
            os.fsync(file.fileno())
        self.close()
        os.replace(new, self.path)
        self.__init__(self.path)

    def close(self) -> None:
        """Close the file."""
        self.file.close()
