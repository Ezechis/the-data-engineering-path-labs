"""Is the watch still looking? This program knows nothing else, and in a firm it runs on another computer.

    python alive.py "2027-02-15 09:20"
"""

import sys
from datetime import datetime, timedelta
from pathlib import Path

LAST_LOOK = Path("last_look.txt")
NIGHT = timedelta(hours=11)          # from the last look of a day to the first look of the next, and one hour more


def main(words: list[str]) -> int:
    """Compare the last look with the clock. The exit code is 1 if the watch has been silent for too long."""
    now = datetime.fromisoformat(words[0])
    if not LAST_LOOK.exists():
        print("the watch has never looked")
        return 1
    last = datetime.fromisoformat(LAST_LOOK.read_text(encoding="utf-8").strip())
    if now - last > NIGHT:
        print(f"NOBODY IS WATCHING. The last look was on {last:%A}, {last.day} {last:%B, at %H:%M}")
        return 1
    print(f"the watch is awake. Its last look was on {last:%A}, {last.day} {last:%B, at %H:%M}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
