"""Fetch what others have put into our folder, and only what is complete.

    python collect.py                looks into inbox/, and keeps each finished file in raw/

Whoever sends a file puts a small one beside it when the big one is done: trades_2027-01-06.csv.done.
In it is the number of lines that the big one must have.
"""

import re
from datetime import date
from pathlib import Path

import land

INBOX = Path("inbox")


def state(file: Path) -> str:
    """Return "complete", or why the file has to stay where it is."""
    done = file.with_name(file.name + ".done")
    if not done.exists():
        return "not finished yet"
    promised, here = int(done.read_text(encoding="utf-8")), len(file.read_text(encoding="utf-8").splitlines()) - 1
    return "complete" if here == promised else f"REFUSED, {promised} lines were promised, and here are {here}"


def main() -> None:
    """Look at every file once."""
    for file in sorted(INBOX.glob("*.csv")):
        found = state(file)
        if found == "complete":
            day = date.fromisoformat(re.search(r"\d{4}-\d{2}-\d{2}", file.name)[0])
            place, is_new = land.keep(file.read_bytes(), "small_firm", day, file.name, day)
            found = f"{'kept in' if is_new else 'we have it in'} {place}"
        print(f"{file.name}: {found}")


if __name__ == "__main__":
    main()
