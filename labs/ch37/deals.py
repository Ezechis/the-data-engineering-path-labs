"""Write the deals into a file of their own, as a chain, and with a door that closes by itself.

    python deals.py orders.csv deals.csv
"""

import csv
import sys

from belt import checked, only_deals, rows
from doors import whole_file


def main(source: str, place: str, most_odd: int = 10) -> int:
    """Write the file, and return how many deals are in it. Too many odd lines, and there is no file."""
    odd: list[str] = []
    count = 0
    with whole_file(place) as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow(["day", "symbol", "quantity", "price_ngn", "country"])
        for deal in only_deals(checked(rows(source), odd)):
            writer.writerow([deal.day, deal.symbol, deal.quantity, deal.price_ngn, deal.country])
            count += 1
            if len(odd) > most_odd:
                raise ValueError(f"odd lines so far: {len(odd)}, the last one {odd[-1]}. Look at this list first")
    print(f"{count:,} deals in {place}, and {len(odd)} lines put aside: {', '.join(odd)}")
    return count


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    try:
        main(sys.argv[1], sys.argv[2])
    except ValueError as problem:
        sys.exit(f"REFUSED: {problem}")
