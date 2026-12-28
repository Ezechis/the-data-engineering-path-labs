"""Which of the eight mistakes would the four checks have found, on the nasty rows?"""

import sys
from pathlib import Path

import duckdb

LAB = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(LAB))
from faults import faults  # noqa: E402

TRADES, ORDERS = "SELECT count(*) FROM trades", "SELECT count(*) FROM orders"
WHAT_IT_SAYS = {
    "1_trades_per_client": ("client_no", {"trades": TRADES}),
    "2_not_a_bank": ("symbol", {}),
    "3_rate_of_each_trade": ("trade_id", {"1": TRADES}),
    "4_shares_per_client": ("name", {"shares": "SELECT sum(quantity) FROM trades"}),
    "5_orders_in_january": ("orders", {}),
    "6_last_trade": ("client_no", {"1": "SELECT count(DISTINCT client_no) FROM trades"}),
    "7_average_rate": ("average_rate", {}),
    "8_orders_per_client": ("client_no", {"orders": ORDERS}),
}

database = duckdb.connect()
for name in ("tables.sql", "nasty.sql"):
    database.execute((LAB / name).read_text(encoding="utf-8"))
for name, (key, totals) in WHAT_IT_SAYS.items():
    question = (LAB / "eight" / f"{name}.sql").read_text(encoding="utf-8")
    found = "; ".join(faults(database, question, key, totals=totals)).replace("1 adds up", "the rows add up")
    print(f"{name:<22}{found or 'nothing found'}")
