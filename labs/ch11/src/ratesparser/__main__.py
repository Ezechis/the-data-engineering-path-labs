"""Print the average central rate for each currency in a file.

    python3 -m ratesparser FILE [--currency NAME] [--verbose]

Exits with 0 if the file can be trusted, and 1 if it cannot.
"""

import argparse
import logging
import sys
from pathlib import Path

from ratesparser import RatesError, average, central_rates, only_currency, read_rates


def main(words: list[str] | None = None) -> int:
    """Do the work, and return the exit code."""
    parser = argparse.ArgumentParser(prog="ratesparser")
    parser.add_argument("file", type=Path, help="a CSV file of rates")
    parser.add_argument("--currency", help="show only this currency")
    parser.add_argument("--verbose", action="store_true", help="say what is being done")
    options = parser.parse_args(words)

    logging.basicConfig(
        level=logging.INFO if options.verbose else logging.WARNING,
        format="%(levelname)s %(name)s: %(message)s",
    )

    try:
        rows = read_rates(options.file)
        if options.currency:
            rows = only_currency(rows, options.currency)
    except (RatesError, FileNotFoundError) as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return 1

    for name, rates in central_rates(rows).items():
        print(f"{name:<16} {len(rates)} rates, average {average(rates)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
