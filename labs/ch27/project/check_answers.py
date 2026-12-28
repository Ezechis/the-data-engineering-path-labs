"""Check the answer of every report: some rows, one row for each key, no blanks, and the right total.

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
    for column, simpler in (totals or {}).items():
        here, there = one(f"SELECT sum({column}) FROM {answer}"), one(simpler)
        if here != there:
            found.append(f"{column} adds up to {here}, and should be {there}")
    return found


def of_every_report(database) -> dict[str, list[str]]:
    """Return the faults of each report."""
    return {name: faults(database, (PROJECT / "reports" / name).read_text(encoding="utf-8"), *rest)
            for name, rest in QUESTIONS.items()}


def main() -> int:
    """Print what was found. The exit code is 1 if there was anything."""
    words, place = sys.argv[1:], "work/markets.duckdb"
    if words[:1] == ["--in"]:
        place, words = words[1], words[2:]
    with duckdb.connect(str(PROJECT / place), read_only=True) as database:
        if words:
            table, key = words
            found = {table: faults(database, f"SELECT * FROM {table}", key)}
        else:
            found = of_every_report(database)
    for name, sentences in found.items():
        print(f"{name:<26}{'; '.join(sentences) or 'nothing found'}")
    return 1 if any(found.values()) else 0


if __name__ == "__main__":
    sys.exit(main())
