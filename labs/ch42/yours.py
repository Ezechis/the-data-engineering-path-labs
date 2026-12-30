"""Look at your own agreement: a folder with contract.yaml, good.csv, bad.csv and next.yaml.

    python yours.py ~/naija-markets/mine/contract42

good.csv has what should come, bad.csv has something that you have been sent, or are afraid of, and next.yaml is
the agreement after a change. It never changes your files.
"""

import sys
from pathlib import Path

import duckdb

from contract import columns, compare, hold_against, read


def trouble(contract: dict, file: Path) -> list[str]:
    """Return what is wrong with a file, without what is only new."""
    with duckdb.connect() as database:
        database.execute("CREATE TABLE came AS SELECT * FROM read_csv($file, header = true, all_varchar = true)", {"file": str(file)})
        return [line for line in hold_against(database, "came", contract) if not line.startswith("new")]


def look(folder: Path) -> list[tuple[bool, str]]:
    """Return what is good, and what is not."""
    contract, later = read(folder / "contract.yaml"), read(folder / "next.yaml")
    people = contract.get("team", {}).get("members", [])
    said = [(len(people) >= 2, f"{len(people)} {'person is' if len(people) == 1 else 'people are'} named" + ("" if len(people) >= 2 else ", and an agreement needs two: who sends it, and who reads it"))]
    silent = [name for name, rule in columns(contract).items() if len(rule.get("description", "").split()) < 4]
    said.append((len(columns(contract)) >= 3 and not silent, f"{len(columns(contract))} columns" + (f", and nobody has said what this is: {', '.join(silent)}" if silent else ", each with a sentence")))
    said.append((bool(contract.get("slaProperties")), "it says when it has to be there" if contract.get("slaProperties") else "it does not say when it has to be there"))
    how = any(line["property"] == "changes" for line in contract.get("customProperties", []))
    said.append((how, "it says how it may be changed" if how else "it does not say how it may be changed"))
    good, bad = trouble(contract, folder / "good.csv"), trouble(contract, folder / "bad.csv")
    said.append((not good, "good.csv is as agreed" if not good else f"good.csv is not: {good[0]}"))
    said.append((bool(bad), f"bad.csv is caught: {bad[0]}" if bad else "bad.csv gets through"))
    found, number = compare(contract, later)
    said.append((bool(found) and later["version"] == number, f"the next one is {later['version']}, and that is right" if found and later["version"] == number
                 else f"the next one calls itself {later['version']}, and it has to be {number}, because: {found[0] if found else 'nothing is different'}"))
    return said


def main(words: list[str]) -> int:
    """Look at the folder, and say what was found."""
    said = look(Path(words[0]).expanduser())
    for good, what in said:
        print(f"{'good ' if good else 'look '} {what}")
    print("Now show it to the other one. It takes two to make an agreement." if all(good for good, _ in said) else "Something is still missing.")
    return 0 if all(good for good, _ in said) else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
