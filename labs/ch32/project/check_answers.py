"""Check the answer of every report: some rows, one row for each key, no blanks, and the right total.

A column that may have gaps is named when it has some. If it is blank in every row, that is a fault.

    python src/check_answers.py                                     every report, on work/markets.duckdb
    python src/check_answers.py --in work/new.duckdb                every report, on another database
    python src/check_answers.py published "rate_date, currency"     one table, and the key that it should have
"""

import sys
from pathlib import Path

import duckdb

PROJECT = Path(__file__).resolve().parents[1]
NAIRA = {"naira": "SELECT sum(quantity * price_ngn) FROM trades"}
TRADES = {"trades": "SELECT count(*) FROM trades"}
EVERY_TRADE = "SELECT trade_id FROM trades"
COMMISSION = {"commission_ngn": """
    SELECT sum(commission_ngn) FROM contract_notes AS n
    WHERE NOT EXISTS (FROM contract_notes AS later WHERE later.trade_id = n.trade_id AND later.note_no > n.note_no)"""}

# For each report: its key, the columns that are never blank, the totals that can be had
# in a simpler way, and, where it is known, a question that lists every key that must be there.
QUESTIONS = {
    "trades_in_dollars.sql": ("trade_id", ["trade_date", "naira"], NAIRA, EVERY_TRADE),
    "dollars_by_day.sql": ("trade_date", ["naira"], NAIRA | TRADES, "SELECT trade_date FROM trades"),
    "dollars_by_week.sql": ("week_begins", ["naira"], NAIRA | TRADES),
    "days_compared.sql": ("trade_date", ["days_in_it"], {}),
    "dollar_five.sql": ("rate_date", ["central", "average"], {}),
    "dollar_beside_prices.sql": ("month", ["prices_up", "food_up"], {}),
    "trades_beside_close.sql": ("trade_id", ["trade_date", "price_ngn"],
                                {"price_ngn": "SELECT sum(price_ngn) FROM trades"}, EVERY_TRADE),
    "commission_by_branch.sql": ("branch", ["trades", "naira"], NAIRA | TRADES | COMMISSION),
    "months_by_branch.sql": ("month, branch", ["trades", "naira", "trading_days"], NAIRA | TRADES | COMMISSION),
    "holdings_by_month.sql": ("day", ["naira", "clients"], {}, "SELECT day FROM month_ends"),
    "cities.sql": ("city", [], {column: NAIRA["naira"] for column in ("as_it_was", "as_it_is")}),
}


def faults(database, question: str, key: str, never_blank=(), totals=None, everyone=None) -> list[str]:
    """Return what is wrong with an answer, one sentence for each fault."""
    answer = f"({question.strip().rstrip(';')})"
    found = []

    def one(sql: str):
        return database.execute(sql).fetchone()[0]

    if one(f"SELECT count(*) FROM {answer}") == 0:
        found.append("there are no rows")
    repeats = f"SELECT {key} FROM {answer} GROUP BY {key} HAVING count(*) > 1"
    twice = one(f"SELECT count(*) FROM ({repeats})")
    if twice:
        found.append(f"{key} comes more than once in {twice} cases")
    if everyone:
        shown = f"SELECT {key} FROM {answer}"
        for words, first, second in (("missing", everyone, shown), ("not expected", shown, everyone)):
            many = one(f"SELECT count(*) FROM (({first}) EXCEPT ({second}))")
            if many:
                found.append(f"{key} is {words} in {many} cases")
    for column in (*key.split(", "), *never_blank):
        blanks = one(f"SELECT count(*) - count({column}) FROM {answer}")
        if blanks:
            found.append(f"{column} is blank in {blanks} rows")
    rows, filled = how_full(database, question)
    for column, many in filled.items():
        if rows and not many and column not in (*key.split(", "), *never_blank):
            found.append(f"{column} is blank in every row")
    for column, simpler in (totals or {}).items():
        here, there = one(f"SELECT sum({column}) FROM {answer}"), one(simpler)
        if here != there:
            found.append(f"{column} adds up to {here}, and should be {there}")
    return found


def text_of(name: str) -> str:
    """Return the question of one report."""
    return (PROJECT / "reports" / name).read_text(encoding="utf-8")


def of_every_report(database) -> dict[str, list[str]]:
    """Return the faults of each report."""
    return {name: faults(database, text_of(name), *rest) for name, rest in QUESTIONS.items()}


def how_full(database, question: str) -> tuple[int, dict[str, int]]:
    """Return how many rows an answer has, and for each column how many of them have something in it."""
    answer = f"({question.strip().rstrip(';')})"
    columns = [name for name, *_ in database.execute(f"DESCRIBE SELECT * FROM {answer}").fetchall()]
    counts = ", ".join(f"count({column})" for column in columns)
    rows, *filled = database.execute(f"SELECT count(*), {counts} FROM {answer}").fetchone()
    return rows, dict(zip(columns, filled))


def blanks(database, question: str) -> list[str]:
    """Say which columns have a gap, one sentence for each. A gap can be right, so it is not a fault."""
    rows, filled = how_full(database, question)
    return [f"{column} is blank in {rows - many} of {rows} rows" for column, many in filled.items() if many < rows]


def lines(name: str, found: list[str], gaps: list[str]) -> list[str]:
    """Return what the table says about one report: its faults in one line, and a line for each gap."""
    return [f"{name:<26}{'; '.join(found) or 'nothing found'}", *(" " * 26 + gap for gap in gaps)]


def main() -> int:
    """Print what was found. The exit code is 1 if there was anything."""
    words, place = sys.argv[1:], "work/markets.duckdb"
    if words[:1] == ["--in"]:
        place, words = words[1], words[2:]
    with duckdb.connect(str(PROJECT / place), read_only=True) as database:
        if words:
            table, key = words
            found, gaps = {table: faults(database, f"SELECT * FROM {table}", key)}, {}
        else:
            found = of_every_report(database)
            gaps = {name: blanks(database, text_of(name)) for name in found}
    for name, sentences in found.items():
        print("\n".join(lines(name, sentences, gaps.get(name, []))))
    return 1 if any(found.values()) else 0


if __name__ == "__main__":
    sys.exit(main())
