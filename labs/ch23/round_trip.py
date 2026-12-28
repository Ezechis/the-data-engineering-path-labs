"""Build every document again from the tables, and say how it differs from the one that came."""

import json
from pathlib import Path

import duckdb


def rebuilt(database, symbol):
    """Return one company's document, made from nothing but the tables."""
    def rows(sql):
        return database.execute(sql, [symbol]).fetchall()

    name, sector, board, listed_on = rows("SELECT name, sector, board, listed_on FROM company WHERE symbol = ?")[0]
    people = rows("SELECT name, role FROM director WHERE symbol = ? ORDER BY name")
    paid = rows("SELECT year, type, per_share, paid_on, currency FROM dividend WHERE symbol = ? ORDER BY paid_on")
    return {
        "symbol": symbol, "name": name, "sector": sector,
        "listing": {"board": board, "listed_on": str(listed_on)},
        "directors": [{"name": n, "role": r} for n, r in people],
        "dividends": [{"year": y, "type": t, "per_share": str(p), "payment": {"date": str(d), "currency": c}}
                      for y, t, p, d, c in paid],
    }


def differences(came, now, path=""):
    """Yield one sentence for each place where two documents differ."""
    if isinstance(came, dict) and isinstance(now, dict):
        for name in [*came, *(n for n in now if n not in came)]:
            place = f"{path}.{name}" if path else name
            if name not in now:
                yield f"{place} is gone"
            elif name not in came:
                yield f"{place} was not there, and is {json.dumps(now[name])} now"
            else:
                yield from differences(came[name], now[name], place)
    elif isinstance(came, list) and sorted(map(str, came)) == sorted(map(str, now)):
        if came != now:
            yield f"{path} are in another order"
    elif isinstance(came, list) and len(came) == len(now):
        for number, pair in enumerate(zip(came, now), start=1):
            yield from differences(*pair, f"{path}[{number}]")
    elif came != now:
        yield f"{path} was {json.dumps(came)}, and is {json.dumps(now)} now"


if __name__ == "__main__":
    documents = json.loads(Path("data/disclosures.json").read_text(encoding="utf-8"))
    with duckdb.connect("companies.duckdb", read_only=True) as database:
        for document in documents:
            print(document["symbol"])
            for sentence in differences(document, rebuilt(database, document["symbol"])):
                print("   ", sentence)
