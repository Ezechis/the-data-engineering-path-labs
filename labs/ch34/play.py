"""Make the table of trades from what has been kept, one answer after the other, the oldest first.

    python play.py                  makes trades.duckdb from raw/

The office is not asked. If the same trade comes in more than one answer, the later one counts.
An answer that names every trade also tells us which ones are no more.
If it takes out more than MOST_GONE at once, it is not believed. And if it has a number that no answer has
brought, no table is made. An answer that is no good stays in raw/. Write its name and the reason into
set_aside.txt, and it is passed over.
"""

import sys
from pathlib import Path

import duckdb
import land

DATABASE = "trades.duckdb"
MOST_GONE = 10
SET_ASIDE = Path("set_aside.txt")
TABLE = """
    CREATE TABLE trades (
        trade_id     VARCHAR        PRIMARY KEY,
        trade_date   DATE           NOT NULL,
        client_no    VARCHAR        NOT NULL,
        symbol       VARCHAR        NOT NULL,
        side         VARCHAR        NOT NULL,
        quantity     INTEGER        NOT NULL,
        price_ngn    DECIMAL(10,2)  NOT NULL,
        branch_code  VARCHAR,
        changed_at   TIMESTAMP      NOT NULL
    )"""
PUT_IN = """
    INSERT INTO trades SELECT * FROM read_csv($file, header = true, all_varchar = true)
    ON CONFLICT (trade_id) DO UPDATE SET
        trade_date = excluded.trade_date, client_no = excluded.client_no, symbol = excluded.symbol,
        side = excluded.side, quantity = excluded.quantity, price_ngn = excluded.price_ngn,
        branch_code = excluded.branch_code, changed_at = excluded.changed_at"""
TAKE_OUT = """
    DELETE FROM trades
    WHERE trade_id NOT IN (SELECT trade_id FROM read_csv($file, header = true, all_varchar = true))"""


def answers(*sources: str) -> list[dict]:
    """Return what has arrived, the oldest first, without what somebody has set aside."""
    text = SET_ASIDE.read_text(encoding="utf-8") if SET_ASIDE.exists() else ""
    aside = {line.split()[0] for line in text.splitlines() if line.strip()}
    found = [line for line in land.register() if line["source"] in sources and line["file"] not in aside]
    if not found:
        raise ValueError("there is no answer from the office in raw/ yet. Ask it first")
    return found


def names_every_trade(line: dict) -> bool:
    """Is a trade that is not in this answer really gone?"""
    return line["source"] == "office_numbers" or Path(line["file"]).stem == "everything"


def numbers(database, place: str) -> set[str]:
    """Return the number of every trade in a table or in a file."""
    return {number for number, in database.execute(f"SELECT trade_id FROM {place}").fetchall()}


def play(database) -> None:
    """Put every answer into the table, in the order in which they came."""
    database.execute(TABLE)
    named = set()
    for line in answers("office_trades", "office_numbers"):
        if line["source"] == "office_trades":
            database.execute(PUT_IN, {"file": line["file"]})
        if names_every_trade(line):
            gone = database.execute(TAKE_OUT, {"file": line["file"]}).fetchone()[0]
            if gone > MOST_GONE:
                raise ValueError(f"{line['file']} would take out {gone} trades. Look at it first")
            named = numbers(database, f"'{line['file']}'")
    missing = sorted(named - numbers(database, "trades"))
    if missing:
        raise ValueError(f"the office has {', '.join(missing)}, and no answer has brought them. Ask for everything")


def main() -> int:
    """Make the table beside the old one. The old one goes only when the new one is whole."""
    beside = Path("new.duckdb")
    beside.unlink(missing_ok=True)
    try:
        with duckdb.connect(beside) as trades:
            play(trades)
            rows, naira = trades.execute("SELECT count(*), sum(quantity * price_ngn) FROM trades").fetchone()
    except (ValueError, duckdb.Error) as problem:
        print(f"REFUSED: {str(problem).splitlines()[0]}", file=sys.stderr)
        beside.unlink()
        return 1
    beside.replace(DATABASE)
    print(f"{DATABASE}: {rows} trades, {naira:,.2f} naira")
    return 0


if __name__ == "__main__":
    sys.exit(main())
