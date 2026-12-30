"""What was dealt on the whole exchange, and how much of it was ours.

    python src/market.py take ~/exchange/2027-01-18.csv     add one day's list up, and keep the totals
    python src/market.py ours                               our part of every day that we have

The exchange's list has 265,000 lines a day. It goes by one line at a time, and only the totals stay here.
docs/market.md says why, and what is put aside. contracts/exchange_list.json says what was agreed about it.
"""

import argparse
import csv
import io
import json
import sys
from collections.abc import Iterable, Iterator
from dataclasses import dataclass, field
from datetime import date
from decimal import Decimal
from pathlib import Path

import duckdb
import land

DATABASE = "work/markets.duckdb"
AGREED = Path(__file__).resolve().parents[1] / "contracts" / "exchange_list.json"
Line = dict[str, str]
HEADINGS = ["day", "symbol", "deals", "shares", "naira"]
MOST_ODD = 10
# A deal has two sides. If one of our clients stands on one of them, that is half of it.
OURS = """
    WITH market AS (
        SELECT * FROM read_csv($files, columns = {
            'day': 'DATE', 'symbol': 'VARCHAR', 'deals': 'BIGINT', 'shares': 'BIGINT', 'naira': 'DECIMAL(18,2)'})),
    us AS (
        SELECT day, symbol, sum(naira) AS naira FROM fact_trades JOIN dim_security USING (security_key) GROUP BY ALL)
    SELECT m.day, sum(m.naira)::DECIMAL(18,2), coalesce(sum(u.naira), 0)::DECIMAL(18,2)
    FROM market AS m LEFT JOIN us AS u USING (day, symbol)
    GROUP BY m.day ORDER BY m.day"""


@dataclass(frozen=True, slots=True)
class Deal:
    """One deal on the exchange, as far as we need it."""

    day: date
    symbol: str
    quantity: int
    price_ngn: Decimal


@dataclass(slots=True)
class Total:
    """What a share has come to so far."""

    deals: int = 0
    shares: int = 0
    naira: Decimal = field(default_factory=Decimal)


def rows(path: Path) -> Iterator[Line]:
    """Take one line after another from the exchange's file, if it has the columns that were agreed."""
    agreement = json.loads(AGREED.read_text(encoding="utf-8"))
    with open(path, encoding="utf-8", newline="") as file:
        lines = csv.DictReader(file)
        if missing := [name for name in agreement["columns"] if name not in (lines.fieldnames or [])]:
            raise ValueError(f"{path.name} has no column {', '.join(missing)}. It was agreed {agreement['agreed']}")
        yield from lines


def deals(lines: Iterable[Line], odd: list[Line]) -> Iterator[Deal]:
    """Let the deals through. Put every line aside, deal or not, that is not as it should be."""
    for line in lines:
        try:
            deal = Deal(date.fromisoformat(line["moment"][:10]), line["symbol"], int(line["quantity"]), Decimal(line["price_ngn"]))
            if deal.quantity <= 0 or deal.price_ngn <= 0:
                raise ValueError("less than something")
        except (ValueError, ArithmeticError):
            odd.append(line)
            if len(odd) > MOST_ODD:
                raise ValueError(f"{len(odd)} odd lines by number {line['line_no']}. Look at this list first") from None
            continue
        if line["what"] == "deal":
            yield deal


def add_up(chain: Iterable[Deal]) -> dict[tuple[date, str], Total]:
    """Add up each day and share. This is all that has to be remembered."""
    totals: dict[tuple[date, str], Total] = {}
    for deal in chain:
        total = totals.setdefault((deal.day, deal.symbol), Total())
        total.deals += 1
        total.shares += deal.quantity
        total.naira += deal.quantity * deal.price_ngn
    return totals


def as_csv(headings: list[str], lines: Iterable[Iterable[object]]) -> bytes:
    """Write lines as a CSV file."""
    text = io.StringIO()
    writer = csv.writer(text, lineterminator="\n")
    writer.writerow(headings)
    writer.writerows(lines)
    return text.getvalue().encode()


def take(path: Path) -> str:
    """Add one day's list up, and keep the totals in raw/. Return a sentence about it."""
    odd: list[Line] = []
    totals = add_up(deals(rows(path), odd))
    days = {day for day, _ in totals}
    if len(days) != 1:
        raise ValueError(f"this list is about {len(days)} days, and it should be about one")
    [day] = days
    kept = as_csv(HEADINGS, ([day, symbol, total.deals, total.shares, total.naira] for (_, symbol), total in sorted(totals.items())))
    place, is_new = land.keep(kept, "market_days", day, "totals.csv")
    if odd or str(day) in land.newest("market_aside"):
        # A better list may have fewer of them, or none. Then the newest copy says so.
        aside = as_csv(["day", "line_no", "line"], ([day, line["line_no"], ",".join(map(str, line.values()))] for line in odd))
        land.keep(aside, "market_aside", day, "lines.csv")
    count = sum(total.deals for total in totals.values())
    return (f"{day}: {count:,} deals in {len(totals)} shares, put aside: {', '.join(line['line_no'] for line in odd) or 'nothing'}, "
            f"{'kept as' if is_new else 'the same as'} {place}")


def ours() -> Iterator[str]:
    """Lay our own trades beside the exchange's totals, a line for each day."""
    files = list(land.newest("market_days").values())
    if not files:
        raise ValueError("no list of the exchange has been taken in yet")
    with duckdb.connect(DATABASE, read_only=True) as database:
        for day, market, us in database.execute(OURS, {"files": files}).fetchall():
            yield f"{day}  {market / 1_000_000:>8,.1f} million naira   ours {us / 1_000_000:>6,.2f}   {us / (2 * market):.3%}"


def main(words: list[str] | None = None) -> int:
    """Do what was asked, and return the exit code."""
    parser = argparse.ArgumentParser(prog="market")
    asked = parser.add_subparsers(dest="asked", required=True)
    asked.add_parser("take").add_argument("file", type=Path, help="the exchange's list of one day")
    asked.add_parser("ours")
    options = parser.parse_args(words)
    try:
        for line in ours() if options.asked == "ours" else [take(options.file)]:
            print(line)
    except (ValueError, OSError, duckdb.Error) as problem:
        print(f"REFUSED: {str(problem).splitlines()[0]}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
