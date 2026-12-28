"""Ten tasks, each done twice: once in SQL, and once in Python. Do they agree, and which is shorter?"""

import inspect
from datetime import timedelta
from decimal import Decimal

import duckdb

SQL = {
    1: """SELECT trade_id FROM trades WHERE quantity > 5000 ORDER BY trade_id""",
    2: """SELECT symbol, count(*) FROM trades GROUP BY symbol ORDER BY symbol""",
    3: """SELECT t.trade_id, c.name FROM trades AS t
          JOIN clients AS c ON c.client_no = t.client_no ORDER BY t.trade_id""",
    4: """SELECT c.client_no FROM clients AS c
          WHERE NOT EXISTS (SELECT 1 FROM trades AS t WHERE t.client_no = c.client_no) ORDER BY c.client_no""",
    5: """SELECT client_no, sum(quantity * price_ngn) AS worth FROM trades
          GROUP BY client_no ORDER BY worth DESC""",
    6: """SELECT client_no, max(trade_id) FROM trades GROUP BY client_no ORDER BY client_no""",
    7: """SELECT trade_id, sum(quantity * price_ngn) OVER (ORDER BY trade_id) FROM trades ORDER BY trade_id""",
    8: """SELECT DISTINCT t.trade_date FROM trades AS t
          LEFT JOIN fx_rate AS r ON r.rate_date = t.trade_date WHERE r.rate_date IS NULL ORDER BY t.trade_date""",
    9: """SELECT CAST(date_trunc('week', trade_date) AS DATE) AS monday, count(*) FROM trades
          GROUP BY monday ORDER BY monday""",
    10: """WITH RECURSIVE bought AS (
               SELECT trade_id, quantity * price_ngn AS cost, row_number() OVER (ORDER BY trade_id) AS n
               FROM trades WHERE side = 'BUY'
           ), walk AS (
               SELECT CAST(0 AS BIGINT) AS n, '' AS trade_id, CAST(1000000 AS DECIMAL(18,2)) AS cash, false AS paid
               UNION ALL
               SELECT b.n, b.trade_id, CASE WHEN b.cost <= w.cash THEN w.cash - b.cost ELSE w.cash END, b.cost <= w.cash
               FROM walk AS w JOIN bought AS b ON b.n = w.n + 1
           )
           SELECT trade_id, cash FROM walk WHERE paid ORDER BY n""",
}


def task_1(trades, clients, rate_days):
    """Trades of more than 5,000 shares."""
    return [(t["trade_id"],) for t in trades if t["quantity"] > 5000]


def task_2(trades, clients, rate_days):
    """Trades in each company."""
    counts = {}
    for t in trades:
        counts[t["symbol"]] = counts.get(t["symbol"], 0) + 1
    return sorted(counts.items())


def task_3(trades, clients, rate_days):
    """Each trade with the client's name."""
    names = {c["client_no"]: c["name"] for c in clients}
    return [(t["trade_id"], names[t["client_no"]]) for t in trades]


def task_4(trades, clients, rate_days):
    """Clients who have never traded."""
    active = {t["client_no"] for t in trades}
    return sorted((c["client_no"],) for c in clients if c["client_no"] not in active)


def task_5(trades, clients, rate_days):
    """What each client traded, the most first."""
    worth = {}
    for t in trades:
        worth[t["client_no"]] = worth.get(t["client_no"], Decimal(0)) + t["quantity"] * t["price_ngn"]
    return sorted(worth.items(), key=lambda pair: pair[1], reverse=True)


def task_6(trades, clients, rate_days):
    """The last trade of each client."""
    last = {t["client_no"]: t["trade_id"] for t in trades}
    return sorted(last.items())


def task_7(trades, clients, rate_days):
    """The total so far, after each trade."""
    so_far, answer = Decimal(0), []
    for t in trades:
        so_far += t["quantity"] * t["price_ngn"]
        answer.append((t["trade_id"], so_far))
    return answer


def task_8(trades, clients, rate_days):
    """Days with a trade and no rate."""
    return sorted({(t["trade_date"],) for t in trades if t["trade_date"] not in rate_days})


def task_9(trades, clients, rate_days):
    """Trades in each week, from its Monday."""
    counts = {}
    for t in trades:
        monday = t["trade_date"] - timedelta(days=t["trade_date"].weekday())
        counts[monday] = counts.get(monday, 0) + 1
    return sorted(counts.items())


def task_10(trades, clients, rate_days):
    """Pay for purchases with 1,000,000 naira, and skip what is too dear."""
    cash, answer = Decimal(1000000), []
    for t in trades:
        cost = t["quantity"] * t["price_ngn"]
        if t["side"] == "BUY" and cost <= cash:
            cash -= cost
            answer.append((t["trade_id"], cash))
    return answer


PYTHON = {number: globals()[f"task_{number}"] for number in SQL}


def as_dictionaries(database, table, key):
    """Return a whole table as a list of dictionaries."""
    answer = database.execute(f"SELECT * FROM {table} ORDER BY {key}")
    names = [column[0] for column in answer.description]
    return [dict(zip(names, row)) for row in answer.fetchall()]


def both_ways(database, number):
    """Return the answer of SQL and the answer of Python."""
    trades = as_dictionaries(database, "trades", "trade_id")
    clients = as_dictionaries(database, "clients", "client_no")
    rate_days = {line["rate_date"] for line in as_dictionaries(database, "fx_rate", "rate_date")}
    return database.execute(SQL[number]).fetchall(), PYTHON[number](trades, clients, rate_days)


def main():
    """Print one line for each task."""
    print(f"{'':<4}{'task':<66}{'SQL':>4}{'Python':>8}  same")
    with duckdb.connect("brokerage.duckdb", read_only=True) as database:
        for number, function in PYTHON.items():
            in_sql, in_python = both_ways(database, number)
            python_lines = len(inspect.getsource(function).splitlines()) - 2
            print(f"{number:>2}  {function.__doc__:<66}{len(SQL[number].splitlines()):>4}{python_lines:>8}"
                  f"  {'yes' if in_sql == in_python else 'NO'}")


if __name__ == "__main__":
    main()
