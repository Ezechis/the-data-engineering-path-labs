"""Look at your own piece: a register kept by hand, and the papers that it names.

    python yours.py FOLDER

In the folder lie register.csv (version,papers,why,name) and a folder papers/. In the column papers stand the names of all
papers that count in this version, with a blank between them.
"""

import csv
import sys
from pathlib import Path


def read(file: Path) -> list[dict[str, str]]:
    """Return the rows of a list."""
    with open(file, encoding="utf-8", newline="") as opened:
        return list(csv.DictReader(opened))


def look(folder: Path) -> list[tuple[bool, str]]:
    """Return the answers: (is it good, what is there to say)."""
    register = read(folder / "register.csv")
    papers = [row["papers"].split() for row in register]
    here = {file.name for file in (folder / "papers").iterdir()}
    named = {name for row in papers for name in row}
    struck = [(before, after) for before, after in zip(papers, papers[1:], strict=False) if set(before) - set(after)]
    names = [row["name"] for row in register if row["name"]]
    lost, idle = sorted(named - here), sorted(here - named)
    said = [
        (len(register) >= 4, f"{len(register)} versions" + ("" if len(register) >= 4 else ", and four are better")),
        ([row["version"] for row in register] == [str(n + 1) for n in range(len(register))], "the versions run on from 1, and none is missing"),
        (all(row["why"].strip() for row in register), "each version says why it is there"),
        (not lost, "every paper that is named lies there" if not lost else f"named, but not there: {', '.join(lost)}. Has somebody thrown it away, or written over it?"),
        (bool(struck), "something was put right with a new paper, and the old one is still there" if struck else "nothing was ever put right. Put one thing right, with a new paper"),
        (bool(names), f"one version has a name: {names[0]}" if names else "no version has a name. Which one did you read out to somebody?"),
    ]
    if idle:
        said.append((True, f"this one belongs to no version, and could go: {', '.join(idle)}"))
    return said


def main() -> None:
    """Say what is good, what is missing, and what the named version says beside today's."""
    folder = Path(sys.argv[1])
    said = look(folder)
    for good, words in said:
        print("good " if good else "look ", words)
    if not all(good for good, _ in said):
        print("Something is still missing.")
        return
    register = read(folder / "register.csv")
    then = next(row for row in register if row["name"])
    for what, row in ((then["name"], then), ("today", register[-1])):
        rows = [line for name in row["papers"].split() for line in read(folder / "papers" / name)]
        print(f"  {what:<26}{len(rows):>2} lines{sum(float(line['amount']) for line in rows):>12,.0f}")
    print("Now show somebody the first line, and let them ask why it is not the second.")


if __name__ == "__main__":
    main()
