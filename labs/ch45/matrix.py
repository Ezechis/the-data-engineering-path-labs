"""Add up a table of weights and points, and find out what the answer depends on.

    python matrix.py matrix.csv

Each line of the file has something that we look at, its weight, and 0 to 3 points for each tool. The last column says why.
"""

import csv
import sys

MOST = 9                                                # the largest weight that anybody would give


def add_up(lines: list[dict[str, str]], tools: list[str], weights: list[int]) -> dict[str, int]:
    """Return the sum of weight times points for each tool."""
    return {tool: sum(weight * int(line[tool]) for weight, line in zip(weights, lines, strict=True)) for tool in tools}


def winner(totals: dict[str, int]) -> str:
    """Return the tool with the most points, or both names if two have the same."""
    best = max(totals.values())
    return " and ".join(tool for tool, points in totals.items() if points == best)


def main(path: str) -> None:
    """Print the totals, and then every single weight that would change the winner."""
    with open(path, encoding="utf-8", newline="") as file:
        lines = list(csv.DictReader(file))
    what, weight, *tools, why = lines[0]
    if any(not line[why].strip() for line in lines):
        sys.exit("A line has no reason. Points without a reason are a feeling")
    weights = [int(line[weight]) for line in lines]
    totals = add_up(lines, tools, weights)
    for tool in sorted(tools, key=lambda name: -totals[name]):
        print(f"{tool:<13} {totals[tool]:>3}")
    first = winner(totals)
    print(f"\n{first} wins. What would have to change?")
    found = 0
    for place, line in enumerate(lines):
        for other in range(MOST + 1):
            tried = [other if at == place else value for at, value in enumerate(weights)]
            if first not in (now := winner(add_up(lines, tools, tried))):
                print(f"  {line[what]}: with a weight of {other} and not {weights[place]}, {now}")
                found += 1
                break
    if not found:
        print(f"  No single weight from 0 to {MOST} does it.")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
