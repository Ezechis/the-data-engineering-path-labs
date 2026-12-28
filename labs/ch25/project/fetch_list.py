"""Fetch a list that somebody publishes, and keep it in raw/ exactly as it came.

    python src/fetch_list.py cbn_inflation

The address is in agreements/cbn_inflation.json. The list does not say for which day it is, so
it gets the day on which it was fetched. If it is the same as the newest one here, byte for byte,
it is not kept again. Whether it is still as agreed is for make_db.sh to say.
"""

import json
import logging
import sys
from datetime import date
from pathlib import Path

import land
from fetcher import FetchError, Settings, fetch

PATIENCE = 60  # seconds without a word before it gives up; the server needs a while to begin


def main(source: str) -> int:
    """Fetch one list and keep it. Return the exit code."""
    logging.basicConfig(format="%(levelname)s %(message)s")
    address = json.loads(Path(f"agreements/{source}.json").read_text(encoding="utf-8"))["address"]
    try:
        body = fetch(address, Settings(address, timeout=PATIENCE))
    except FetchError as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return 1
    here = list(land.newest(source).values())
    if here and Path(here[-1]).read_bytes() == body:
        print("the same as", here[-1])
        return 0
    place, _ = land.keep(body, source, date.today(), "list.json")
    print("kept", place)
    return 0


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:]))
