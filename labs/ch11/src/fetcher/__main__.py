"""Fetch one day's file.

    python3 -m fetcher 2025-01-13 [--into inbox]

The settings come from RATES_URL, RATES_KEY, RATES_TIMEOUT and RATES_TRIES. The exit
code is 0 if the file is there, 3 if nothing was published that day, and 1 otherwise.
"""

import argparse
import logging
import sys
from datetime import date
from pathlib import Path

from fetcher import FetchError, NotPublished, SettingsError, download_day, read_settings


def main(words: list[str] | None = None) -> int:
    """Do the work, and return the exit code."""
    parser = argparse.ArgumentParser(prog="fetcher")
    parser.add_argument("day", type=date.fromisoformat, help="the day to fetch, like 2025-01-13")
    parser.add_argument("--into", type=Path, default=Path("inbox"), help="the folder to save it in")
    options = parser.parse_args(words)
    logging.basicConfig(format="%(levelname)s %(message)s")

    try:
        path, written = download_day(options.day, read_settings(), options.into)
    except NotPublished as error:
        print(f"NOTHING PUBLISHED: {error}", file=sys.stderr)
        return 3
    except (FetchError, SettingsError) as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return 1
    print("saved" if written else "no change in", path.as_posix())
    return 0


if __name__ == "__main__":
    sys.exit(main())
