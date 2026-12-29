"""Make the list of trades from what the office has answered, one answer after the other, the oldest first.

    python src/play.py                  writes work/trades.parquet and work/trade_branch.parquet

Each answer is held against its agreement first. If one does not fit, nothing is written, and the code is 1.
If the same trade comes in more than one answer, the later one counts. An answer that names every trade also
tells us which ones are no more. If it takes out more than MOST_GONE at once, it is not believed. And if it has
a number that no answer has brought, nothing is written either. An answer that is no good stays in raw/. Write
its name and the reason into docs/set-aside.txt, and it is passed over.
"""

import json
import sys
from pathlib import Path

import agree
import duckdb
import land

SOURCES = ("office_trades", "office_numbers")
MOST_GONE = 10
SET_ASIDE = Path("docs/set-aside.txt")
KEEP_THE_LATER = """
    INSERT INTO trades SELECT * FROM read_parquet($file)
    ON CONFLICT (trade_id) DO UPDATE SET
        trade_date = excluded.trade_date, client_no = excluded.client_no, symbol = excluded.symbol,
        side = excluded.side, quantity = excluded.quantity, price_ngn = excluded.price_ngn,
        branch_code = excluded.branch_code, changed_at = excluded.changed_at"""
TAKE_OUT = "DELETE FROM trades WHERE trade_id NOT IN (SELECT trade_id FROM read_parquet($file))"
LISTS = {
    "trades": "SELECT trade_id, trade_date, client_no, symbol, side, quantity, price_ngn FROM trades ORDER BY trade_id",
    "trade_branch": "SELECT trade_id, branch_code FROM trades WHERE branch_code IS NOT NULL ORDER BY trade_id",
}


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


def empty_table(database) -> None:
    """Make the table, with the columns and the types of the agreement."""
    columns = json.loads(Path("agreements/office_trades.json").read_text(encoding="utf-8"))["columns"]
    words = ", ".join(f"{name} {rule['type']}" for name, rule in columns.items())
    database.execute(f"CREATE TABLE trades ({words}, PRIMARY KEY (trade_id))")


def play(database) -> None:
    """Put the answers into the table, in the order in which they came."""
    named = set()
    for line in answers(*SOURCES):
        let_in = "work/answer.parquet"
        if agree.main(f"agreements/{line['source']}.json", line["file"], let_in):
            raise ValueError(f"{line['file']} is not as agreed")
        if line["source"] == "office_trades":
            database.execute(KEEP_THE_LATER, {"file": let_in})
        if names_every_trade(line):
            gone = database.execute(TAKE_OUT, {"file": let_in}).fetchone()[0]
            if gone > MOST_GONE:
                raise ValueError(f"{line['file']} would take out {gone} trades. Look at it first")
            named = numbers(database, f"'{let_in}'")
    missing = sorted(named - numbers(database, "trades"))
    if missing:
        raise ValueError(f"the office has {', '.join(missing)}, and no answer has brought them. Ask for everything")


def write(database) -> None:
    """Write both lists. Each gets its name only when it is whole."""
    for name, question in LISTS.items():
        database.execute(f"COPY ({question}) TO 'work/{name}.new' (FORMAT parquet)")
        Path(f"work/{name}.new").replace(f"work/{name}.parquet")


def main() -> int:
    """Play every answer that we have kept."""
    with duckdb.connect() as database:
        empty_table(database)
        try:
            play(database)
        except ValueError as problem:
            print(f"REFUSED: {problem}", file=sys.stderr)
            return 1
        write(database)
        print(f"the office has {database.execute('SELECT count(*) FROM trades').fetchone()[0]} trades, as far as we know")
    return 0


if __name__ == "__main__":
    sys.exit(main())
