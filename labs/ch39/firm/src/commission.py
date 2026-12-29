"""What does a trade cost the client? docs/commission.md has the words of the agreement."""

from dataclasses import dataclass
from datetime import date
from decimal import Decimal

USUAL = Decimal("1.00")                                 # per cent, in a branch
IN_THE_APP = Decimal("0.50")
AGREED = {"0020981": Decimal("0.25")}                   # Harmattan Farms Ltd
KOBO = Decimal("0.01")


@dataclass(frozen=True)
class Trade:
    """One trade, as far as it is needed here."""

    day: date
    client_no: str
    branch: str                                         # empty, if it was made in the app
    naira: Decimal


def commission(trade: Trade) -> Decimal:
    """Return the commission for one trade, in naira."""
    percent = AGREED.get(trade.client_no, USUAL if trade.branch else IN_THE_APP)
    return (trade.naira * percent / 100).quantize(KOBO)
