"""Choose with a table: first what must be so, then the points, and then what the answer depends on.

    python choose.py            reads musts.csv and offers.csv

What must be so comes first, because no number of points makes up for it.
"""

import csv
import sys

import matrix                                                         # from Lab 37, as it was


def read(path: str) -> list[dict[str, str]]:
    """Return the lines of a table."""
    with open(path, encoding="utf-8", newline="") as file:
        return list(csv.DictReader(file))


def out(musts: list[dict[str, str]]) -> dict[str, str]:
    """Return each offer that breaks a must, and which one."""
    return {offer: f"{line['must']}? {answer}" for line in musts for offer, answer in line.items() if offer != "must" and answer != "yes"}


def main() -> None:
    """Say who is out, and let the table of Lab 37 do the rest."""
    lines, gone = read("offers.csv"), out(read("musts.csv"))
    for offer, reason in gone.items():
        print(f"OUT  {offer}. {reason}")
    if any(not line["why"].strip() for line in lines):
        sys.exit("A line has no reason. Points without a reason are a feeling")
    offers = [name for name in lines[0] if name not in ("what we look at", "weight", "why", *gone)]
    weights = [int(line["weight"]) for line in lines]
    totals = matrix.add_up(lines, offers, weights)
    first = matrix.winner(totals)
    print("\n" + "\n".join(f"{offer:<16}{totals[offer]:>3}" for offer in sorted(offers, key=lambda name: -totals[name])))
    print(f"\n{first} wins. What would have to change?")
    for place, line in enumerate(lines):
        for other in sorted(range(matrix.MOST + 1), key=lambda weight: abs(weight - weights[place])):      # the nearest first
            now = matrix.winner(matrix.add_up(lines, offers, [other if at == place else weight for at, weight in enumerate(weights)]))
            if now != first:
                print(f"  {line['what we look at']}: with a weight of {other} and not {weights[place]}, {now}")
                break


if __name__ == "__main__":
    main()
