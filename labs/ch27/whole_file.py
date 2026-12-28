"""Save by writing the whole file again. What happens when the light goes?

    python3 whole_file.py            the light goes in the middle of the last save
    python3 whole_file.py --beside   the same, but the new file is written beside the old one
"""

import os
import sys
from pathlib import Path

from changes import CHANGES, changes

BALANCES = Path("work/balances.txt")


def as_text(balances: dict[str, str]) -> str:
    """Return the whole file."""
    return "".join(f"{client_no}\t{balance}\n" for client_no, balance in sorted(balances.items()))


def save(balances: dict[str, str], light_goes_after: int | None = None) -> None:
    """Write over the file. If the light goes, only so many characters get there."""
    BALANCES.write_text(as_text(balances)[:light_goes_after], encoding="utf-8", newline="")


def save_beside(balances: dict[str, str], light_goes_after: int | None = None) -> None:
    """Write a new file beside the old one, and give it the name when it is complete."""
    new = BALANCES.with_suffix(".part")
    new.write_text(as_text(balances)[:light_goes_after], encoding="utf-8", newline="")
    if light_goes_after is None:
        os.replace(new, BALANCES)


def main(how) -> None:
    """Save all changes but one, and lose the light during the last save."""
    BALANCES.parent.mkdir(exist_ok=True)
    everything = changes()
    balances = dict(everything[:-1])
    how(balances)
    whole = len(as_text(balances))
    print(f"before: {len(balances):,} clients in {whole:,} bytes")
    how(balances | dict(everything[-1:]), light_goes_after=whole // 2)
    print(f"after:  {len(BALANCES.read_text(encoding='utf-8').splitlines()):,} clients")
    print(f"To save {CHANGES:,} changes like this, {CHANGES * whole / 1e6:,.0f} MB must be written.")


if __name__ == "__main__":
    main(save_beside if "--beside" in sys.argv else save)
