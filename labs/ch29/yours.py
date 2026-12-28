"""Look at the function that you have written: how many days old is the newest history in the depot?

    python yours.py ~/naija-markets/mine/how_old.py

The file should hold a function days_old(names, today). It gets the names of everything in the depot, in any order,
and a date. It returns a number of days, or None if there is no history. The depot itself is not needed here.
"""

import importlib.util
import sys
from datetime import date
from pathlib import Path

FIRST = "history/2026-12-04T171502-0a1b2c3d4e5f.bundle"
SECOND = "history/2026-12-18T170210-9f8e7d6c5b4a.bundle"
RATES = "raw/cbn_day/2026-12-24/1/list.json"
CASES = [
    ([FIRST], date(2026, 12, 11), 7, "one history, and a week has gone by"),
    ([FIRST, SECOND], date(2026, 12, 20), 2, "two histories"),
    ([SECOND, FIRST], date(2026, 12, 20), 2, "two histories, and the newest is not the last in the list"),
    ([FIRST, RATES], date(2026, 12, 25), 21, "another file in the depot has a newer day in its name"),
    ([SECOND], date(2026, 12, 18), 0, "the history is from today"),
    ([SECOND], date(2027, 1, 2), 15, "the year has changed"),
    ([RATES], date(2026, 12, 25), None, "there is no history at all"),
]


def read_function(path: Path):
    """Return the function days_old from the reader's file."""
    plan = importlib.util.spec_from_file_location("yours_how_old", path)
    module = importlib.util.module_from_spec(plan)
    plan.loader.exec_module(module)
    return module.days_old


def fault(days_old) -> str:
    """Return the first case in which the function is wrong, or nothing."""
    for names, today, wanted, what in CASES:
        try:
            got = days_old(list(names), today)
        except Exception as problem:  # whatever goes wrong in the reader's code is an answer
            return f"{what}: it stops with {type(problem).__name__}: {problem}"
        if got != wanted or isinstance(got, bool):
            return f"{what}: it should return {wanted}, and it returns {got!r}"
    return ""


def main(file: str) -> int:
    """Say whether the function works. The exit code is 1 if it does not."""
    path = Path(file).expanduser()
    if not path.is_file():
        print(f"There is no file {file}")
        return 1
    try:
        found = fault(read_function(path))
    except AttributeError:
        found = "there is no function days_old in it"
    except SyntaxError as problem:
        found = f"Python cannot read line {problem.lineno}: {problem.msg}"
    print(f"{path.name}: NOT YET. {found}" if found else f"{path.name} works, in all {len(CASES)} cases")
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:]) if len(sys.argv) == 2 else __doc__)
