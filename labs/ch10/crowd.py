"""A thousand programs ask one server for a file in the same second.

    python3 crowd.py

The server can answer 200 of them in a second. The others wait, and try again after
1, 2, 4 and 8 seconds. First they all wait for exactly that long. Then each of them
waits for a time picked at random, up to that long.
"""

import random

PROGRAMS = 1000
ROOM = 200
SECONDS = 20


def crowd(jitter: bool) -> list[int]:
    """Return how many programs ask in each second."""
    random.seed(10)
    asking = {second: [] for second in range(1000)}
    asking[0] = [1] * PROGRAMS  # each number is how long that program will wait next
    counts = []
    for second in range(SECONDS):
        counts.append(len(asking[second]))
        for wait in asking[second][ROOM:]:
            pause = random.randint(1, wait) if jitter else wait
            asking[second + pause].append(wait * 2)
    return counts


for title, jitter in (("All wait for the same time", False), ("Each picks a time at random", True)):
    print(title)
    for second, count in enumerate(crowd(jitter)):
        if count:
            print(f"{second:>4} s {count:>5}  {'#' * (count // 20)}".rstrip())
    print()
