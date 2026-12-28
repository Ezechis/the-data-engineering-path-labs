"""Look at the agreement that you have written. It should let in one list, and refuse three.

    python yours.py ~/naija-markets/mine/bureau.json

The lists are in bureau/. A bureau de change sends one each day: the day, the branch, two rates and a note.
"""

import json
import sys
from pathlib import Path

import duckdb

import agree

LAB = Path(__file__).resolve().parent
GOOD = "2026-04-08.csv"
HINTS = {
    "2026-04-09.csv": "Look at its first column. Which type would not take that?",
    "2026-04-10.csv": "Look at the rates in its first line. Which type would not take them?",
    "2026-04-13.csv": "Look at its branches. What do the names of the others look like?",
}


def look(agreement: str) -> list[str]:
    """Hold every list against the agreement. Return what is not as it should be."""
    print(f"The list of {GOOD[:10]} is good. The others are not.")
    if agree.main(agreement, str(LAB / "bureau" / GOOD)):
        return [f"{GOOD} should be let in"]
    faults = []
    for name, hint in HINTS.items():
        if not agree.main(agreement, str(LAB / "bureau" / name)):
            faults.append(f"{name} should be refused. {hint}")
    return faults


def main(file: str) -> int:
    """Say whether the agreement works. The exit code is 1 if it does not."""
    path = Path(file).expanduser()
    if not path.is_file():
        print(f"There is no file {file}")
        return 1
    try:
        faults = look(str(path))
    except json.JSONDecodeError as problem:
        faults = [f"it is not JSON yet. Look at line {problem.lineno}, or at the end of the line above it"]
    except KeyError as problem:
        faults = [f"{problem} is missing in it. Compare it with agreements/accounts.json"]
    except duckdb.Error as problem:
        faults = [f"DuckDB does not know what to do with it. {str(problem).splitlines()[0]}"]
    print("\n".join(f"{path.name}: NOT YET. {fault}" for fault in faults) if faults else
          f"{path.name} works. One is let in, and {len(HINTS)} are refused")
    return 1 if faults else 0


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:]) if len(sys.argv) == 2 else __doc__)
