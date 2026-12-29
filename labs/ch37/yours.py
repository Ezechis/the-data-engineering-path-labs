"""Put your station on a belt that never ends, and see whether it keeps up.

    python yours.py mine/no_repeats.py

Your file has a function without_repeats(rows). Each row is a dictionary. It lets a row through unless its line_no
is the same as that of the row just before.
"""

import importlib.util
import sys
from collections.abc import Iterable, Iterator
from itertools import count, islice
from pathlib import Path
from types import ModuleType

PATIENCE = 50_000                                       # rows that a station may take before it gives one


class NotYet(Exception):
    """Something is not right yet, and this says what."""


def numbered(numbers: Iterable[str]) -> Iterator[dict[str, str]]:
    """Make a row for each number."""
    return ({"line_no": number, "what": "deal"} for number in numbers)


def endless() -> Iterator[dict[str, str]]:
    """Send every number twice, and never stop. But somebody who only takes and gives nothing is stopped."""
    for number in count(1):
        if number > PATIENCE:
            raise NotYet(f"It has taken {2 * PATIENCE:,} rows, and has not given one. This belt has no end to wait for")
        yield from numbered([f"{number:09d}"] * 2)


def load(path: Path) -> ModuleType:
    """Read the reader's file as a module."""
    plan = importlib.util.spec_from_file_location("yours_own", path)
    if plan is None or plan.loader is None:
        raise NotYet("Python cannot read this file. Does its name end in .py?")
    module = importlib.util.module_from_spec(plan)
    plan.loader.exec_module(module)
    if not hasattr(module, "without_repeats"):
        raise NotYet("There is no function without_repeats in it")
    return module


def look(station) -> None:
    """Try the station with short lists first, and then with the endless belt."""
    cases = {
        "one row twice in a row": (["1", "2", "2", "3"], ["1", "2", "3"]),
        "the same row three times": (["7", "7", "7"], ["7"]),
        "a list with nothing in it": ([], []),
        "a first row without a number": (["", "1"], ["", "1"]),
    }
    first = [row["line_no"] for row in islice(station(endless()), 3)]
    if first != ["000000001", "000000002", "000000003"]:
        raise NotYet(f"From the endless belt came {', '.join(first) or 'nothing'}. Wanted: the first three numbers, once each")
    for words, (given, wanted) in cases.items():
        got = [row["line_no"] for row in station(numbered(given))]
        if got != wanted:
            raise NotYet(f"With {words}, it let {len(got)} rows through, and it should be {len(wanted)}")
    got = [row["line_no"] for row in station(numbered(["1", "2", "1"]))]
    if got != ["1", "2", "1"]:
        raise NotYet("It threw away a row that was not the same as the one just before. So it remembers more than one number, "
                     "and on a long belt that would fill the room")


def main(file: str) -> int:
    """Say whether the station can stand at the belt. The exit code is 1 if it cannot."""
    path = Path(file).expanduser()
    if not path.is_file():
        print(f"There is no file {path}")
        return 1
    try:
        look(load(path).without_repeats)
    except NotYet as problem:
        print(f"{path.name}: NOT YET. {problem}")
        return 1
    except Exception as problem:                        # whatever the reader's code may do
        print(f"{path.name}: NOT YET. It stopped with {type(problem).__name__}: {problem}")
        return 1
    print(f"{path.name}: it lets each number through once, it remembers one of them, and it need not wait for the end")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]) if len(sys.argv) == 2 else __doc__)
