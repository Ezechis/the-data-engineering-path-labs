"""Tunde's job. It runs every morning at six, and puts yesterday on the sales page.

    python tunde.py

It looks at the clock, takes one day off, and adds the trades of that day.
"""

from datetime import timedelta
from pathlib import Path

import duckdb

PAGE = """
    CREATE TABLE IF NOT EXISTS sales (day DATE, branch VARCHAR, symbol VARCHAR, trades INTEGER, naira DECIMAL(18,2))"""

with duckdb.connect("page.duckdb") as page:
    page.execute("ATTACH 'office.duckdb' AS office (READ_ONLY)")
    page.execute(PAGE)
    now = page.execute("SELECT now FROM office.clock").fetchone()[0]
    yesterday = now.date() - timedelta(days=1)
    page.execute(f"INSERT INTO sales {Path('page.sql').read_text(encoding='utf-8')}", {"day": yesterday})
    print(f"{now:%a %d %b, %H:%M}. Yesterday is on the page")
