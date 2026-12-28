"""Fetch the Central Bank's list of inflation figures, and keep the list as it came.

    python src/cbn_inflation.py

The National Bureau of Statistics works the figures out. The Central Bank lists them, with
one record for each month since January 2003. New figures come once a month.
"""

import json
import logging
import sys
from pathlib import Path

from fetcher import FetchError, Settings, fetch, save

# Source: what the inflation page of cbn.gov.ng asks for. Seen on 26 December 2026.
INFLATION_URL = "https://www.cbn.gov.ng/api/GetAllInflationRates"
SAVED_AS = Path("raw/cbn_inflation.json")
PATIENCE = 60  # seconds without a word before it gives up


def main() -> int:
    """Fetch the list, unless it is here already. Return the exit code."""
    logging.basicConfig(format="%(levelname)s %(message)s")
    if SAVED_AS.exists():
        print(f"{SAVED_AS.as_posix()} is here already. Delete it if you want a new one")
        return 0
    try:
        body = fetch(INFLATION_URL, Settings(INFLATION_URL, timeout=PATIENCE))
        months = sorted((record["tyear"], record["tmonth"]) for record in json.loads(body))
    except FetchError as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return 1
    except (ValueError, KeyError, TypeError):
        print("ERROR: the answer is not a list of months. Has the publisher changed it?", file=sys.stderr)
        return 1
    if not months:
        print("ERROR: the list is empty", file=sys.stderr)
        return 1
    save(body, SAVED_AS)
    first, last = (f"{year}-{month:02d}" for year, month in (months[0], months[-1]))
    print(f"saved {SAVED_AS.as_posix()}: {len(months)} months, from {first} to {last}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
