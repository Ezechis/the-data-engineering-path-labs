"""A file that has its name only when everything is in it."""

from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path
from typing import TextIO


@contextmanager
def whole_file(path: str) -> Iterator[TextIO]:
    """Open a file for writing. If anything goes wrong, it was never there."""
    part = Path(f"{path}.part")
    with part.open("w", encoding="utf-8", newline="") as file:
        try:
            yield file
        except BaseException:
            file.close()
            part.unlink()
            raise
    part.replace(path)
