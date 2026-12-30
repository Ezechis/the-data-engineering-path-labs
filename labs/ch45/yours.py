"""Look at your own piece: something that you pay for, in two ways, and the amount at which the answer changes.

    python yours.py FOLDER

In the folder lie ways.csv (way,a_month,each,where_from), use.csv (month,how_many) and answer.csv (now,other,turns_at,look_again).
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
    ways = {row["way"]: (float(row["a_month"]), float(row["each"])) for row in read(folder / "ways.csv")}
    bare = [row["way"] for row in read(folder / "ways.csv") if not row["where_from"].strip()]
    use, [answer] = [float(row["how_many"]) for row in read(folder / "use.csv")], read(folder / "answer.csv")
    said = [(len(ways) >= 2, f"{len(ways)} ways to pay"), (len(use) >= 4, f"{len(use)} months counted" + ("" if len(use) >= 4 else ", and four are better")),
            (not bare, "each price says where it comes from" if not bare else f"where does this price come from? {', '.join(bare)}")]
    if not {answer["now"], answer["other"]} <= ways.keys():
        return [*said, (False, "the names in answer.csv are not those in ways.csv")]
    (fixed, each), (other_fixed, other_each) = ways[answer["now"]], ways[answer["other"]]
    cost = {way: a_month + each_one * sum(use) / len(use) for way, (a_month, each_one) in ways.items()}
    best = min(cost, key=lambda way: cost[way])
    said.append((best == answer["now"], f"with {sum(use) / len(use):,.0f} a month, the cheapest is: {best}, {cost[best]:,.0f}" + ("" if best == answer["now"] else f". You say: {answer['now']}, {cost[answer['now']]:,.0f}")))
    if (other_fixed - fixed) * (each - other_each) <= 0:
        return [*said, (False, "one of the two is cheaper for every amount. Has a cost been left out?")]
    turns = (other_fixed - fixed) / (each - other_each)
    right = abs(turns - float(answer["turns_at"])) <= 0.02 * turns
    said.append((right, f"the two cost the same at {turns:,.0f} a month" + ("" if right else f", and not at {float(answer['turns_at']):,.0f}")))
    said.append((bool(answer["look_again"].strip()), f"look again: {answer['look_again']}" if answer["look_again"].strip() else "when will you look again?"))
    return said


def main() -> None:
    """Say what is good and what is missing."""
    said = look(Path(sys.argv[1]))
    for good, words in said:
        print("good " if good else "look ", words)
    print("Now ask somebody who pays for it whether a cost is missing." if all(good for good, _ in said) else "Something is still missing.")


if __name__ == "__main__":
    main()
