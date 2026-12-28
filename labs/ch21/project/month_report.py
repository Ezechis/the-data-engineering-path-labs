"""Bring the database up to date, and write the report of one month. Run it from the project's folder:

    python src/month_report.py 2026-01
"""

import os
import sys
from datetime import date
from pathlib import Path

import duckdb

DATABASE = "work/markets.duckdb"
QUESTION = """
    SELECT trade_date, trades, naira, dollars, without_a_rate
    FROM days_in_dollars
    WHERE date_trunc('month', trade_date) = ?
    ORDER BY trade_date
"""


def first_day(text: str) -> date:
    """Turn 2026-01 into the first day of that month. Anything else is refused."""
    return date.fromisoformat(text + "-01")


def days_of(database, month: date) -> list[tuple]:
    """Return one row for each day of the month that has a trade."""
    return database.execute(QUESTION, [month]).fetchall()


def as_text(month: date, days: list[tuple]) -> str:
    """Make the page. A blank stays a blank, and the page says how many there are."""
    lines = [f"# Trades of {month:%B %Y}", "", "| Day | Trades | Naira | Dollars |", "| --- | ---: | ---: | ---: |"]
    for day, trades, naira, dollars, _ in days:
        lines.append(f"| {day:%d %b} | {trades} | {naira:,.2f} | {'no rate' if dollars is None else format(dollars, ',.2f')} |")
    missing = sum(row[4] for row in days)
    return "\n".join([*lines, "", f"Trades without a rate, which are not in the dollars: {missing}", ""])


def main() -> None:
    """Load, ask, and write. The old page stays until the new one is complete."""
    try:
        month = first_day(sys.argv[1])
    except (IndexError, ValueError):
        sys.exit("Say which month, like this: python src/month_report.py 2026-01")
    with duckdb.connect(DATABASE) as database:
        database.execute(Path("sql/history.sql").read_text(encoding="utf-8"))
        days = days_of(database, month)
    page = Path(f"work/{month:%Y-%m}.md")
    unfinished = page.with_suffix(".part")
    unfinished.write_text(as_text(month, days), encoding="utf-8")
    os.replace(unfinished, page)
    print(f"wrote {page.as_posix()}: {len(days)} days")


if __name__ == "__main__":
    main()
