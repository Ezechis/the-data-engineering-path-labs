"""Look at your own rights: a folder with cards.csv, doors.csv, meant.csv, and the files in rights/.

    python yours.py ~/naija-markets/mine/rights43

It never changes your files.
"""

import sys
from pathlib import Path

from rights import cards, different, doors, meant


def look(folder: Path) -> list[tuple[bool, str]]:
    """Return what is good, and what is not."""
    held, ways, wanted = cards(folder), doors(folder), meant(folder)
    lines = [line for own in held.values() for line in own]
    said = [(len(held) >= 3, f"{len(held)} cards" + ("" if len(held) >= 3 else ", and three are better: somebody has to be refused somewhere"))]
    said.append((len(ways) >= 4, f"{len(ways)} doors" + ("" if len(ways) >= 4 else ", and four are better")))
    wide = sorted({f"{line.file}, {line.name}" for line in lines if line.effect == "Allow" and "*" in line.actions})
    said.append((not wide, "no card may do everything" if not wide else f"this one may do everything: {wide[0]}"))
    never = any(line.effect == "Deny" for line in lines)
    said.append((never, "one line says what may never happen" if never else "no line says what may never happen, whatever else is written"))
    open_doors = [door for door in ways if all(wanted[card, door] for card in held)]
    said.append((not open_doors, "nobody has a card for nothing" if not open_doors else f"everybody may do this, so it needs no card: {open_doors[0]}"))
    wrong = different(held, folder)
    said.append((not wrong, "every card may do what was meant" if not wrong else f"that is not what you meant: {wrong[0]}"))
    return said


def main(words: list[str]) -> int:
    """Look at the folder, and say what was found."""
    said = look(Path(words[0]).expanduser())
    for good, what in said:
        print(f"{'good ' if good else 'look '} {what}")
    print("Now give it to somebody who holds one of the cards. What would they miss?" if all(good for good, _ in said) else "Something is still missing.")
    return 0 if all(good for good, _ in said) else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
