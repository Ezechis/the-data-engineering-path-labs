"""Fetch every rate that the Central Bank has published, and keep the list as it came.

    python src/cbn_history.py

The list is long: about 8 MB in December 2026, with rates since December 2001. So this
fetches it once. After that, the copy in raw/ is there to use. cbn_day.py is for new days.
"""

import json
import logging
import sys
from pathlib import Path

from fetcher import FetchError, Settings, fetch, save

# Source: what the exchange-rate page of cbn.gov.ng asks for. Seen on 26 December 2026.
HISTORY_URL = "https://www.cbn.gov.ng/api/GetAllExchangeRates"
SAVED_AS = Path("raw/cbn_history.json")
PATIENCE = 60  # seconds without a word before it gives up; the server needs a while to begin


def main() -> int:
    """Fetch the list, unless it is here already. Return the exit code."""
    logging.basicConfig(format="%(levelname)s %(message)s")
    if SAVED_AS.exists():
        print(f"{SAVED_AS.as_posix()} is here already. Delete it if you want a new one")
        return 0
    try:
        body = fetch(HISTORY_URL, Settings(HISTORY_URL, timeout=PATIENCE))
        days = sorted({rate["ratedate"] for rate in json.loads(body)})
    except FetchError as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return 1
    except (ValueError, KeyError, TypeError):
        print("ERROR: the answer is not a list of rates. Has the publisher changed it?", file=sys.stderr)
        return 1
    if not days:
        print("ERROR: the list is empty", file=sys.stderr)
        return 1
    save(body, SAVED_AS)
    print(f"saved {SAVED_AS.as_posix()}: {len(days)} days, from {days[0]} to {days[-1]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
