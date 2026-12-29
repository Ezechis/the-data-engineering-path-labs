"""One way to answer the first question: the largest deal of each share, in naira.

    python biggest.py orders.csv
"""

import sys
from decimal import Decimal

from belt import Event, checked, only_deals, rows


def naira(deal: Event) -> Decimal:
    """Return what was paid."""
    return deal.quantity * deal.price_ngn


biggest: dict[str, Event] = {}
for deal in only_deals(checked(rows(sys.argv[1]), [])):
    if deal.symbol not in biggest or naira(deal) > naira(biggest[deal.symbol]):
        biggest[deal.symbol] = deal

for symbol, deal in sorted(biggest.items()):
    print(f"{symbol:<10}  line {deal.line_no} on {deal.day}  {deal.quantity:>7,} shares  {naira(deal):>13,.2f} naira")
