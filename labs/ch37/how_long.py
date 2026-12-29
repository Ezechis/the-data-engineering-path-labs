"""Start some programs, one after the other, five times round, and show the best time of each.

    python how_long.py orders.csv belt.py early.py

Whatever else a computer is doing can only make a program slower. So the best time says most about the program.
"""

import subprocess
import sys
import time

ROUNDS = 5


def main(path: str, programs: list[str]) -> None:
    """Take the time, and throw the answers away."""
    best = dict.fromkeys(programs, float("inf"))
    for _ in range(ROUNDS):
        for program in programs:
            begun = time.perf_counter()
            subprocess.run([sys.executable, program, path], stdout=subprocess.DEVNULL, check=True)
            best[program] = min(best[program], time.perf_counter() - begun)
    for program, seconds in best.items():
        print(f"{program:<10} {seconds:5.1f} seconds")


if __name__ == "__main__":
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2:])
