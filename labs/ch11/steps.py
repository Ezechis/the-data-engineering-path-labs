"""Read the report of a build, and say which steps were kept from last time.

    docker build --progress=plain -t fetch:1 . 2>&1 | python3 steps.py
"""

import re
import sys

steps: dict[str, tuple[int, str]] = {}
kept: set[str] = set()
for line in sys.stdin:
    if found := re.match(r"(#\d+) \[(?:\w+ )?(\d+)/\d+\] (.*)", line):
        steps[found[1]] = int(found[2]), found[3]
    elif found := re.match(r"(#\d+) CACHED", line):
        kept.add(found[1])
    elif "ERROR" in line:
        sys.exit(line.strip())

for number, (_, step) in sorted(steps.items(), key=lambda item: item[1]):
    if not step.startswith("FROM"):
        print("kept      " if number in kept else "made again", step)
