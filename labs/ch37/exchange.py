"""Make some days of the exchange's big list. Every order and every deal of the whole exchange is in it.

    python exchange.py 2026-01-12 2 orders.csv        two trading days, beginning with that Monday

All of 2026 has 67 million lines, and 4.3 GB. Nobody wants to wait for that in a lab, so take two days.
Everything in it is invented. Each line is worked out from its number, so it is the same on every computer.
"""

import sys
from datetime import date

import duckdb

BEGINNING = date(2026, 1, 12)                           # the Monday with line number 1
A_DAY = 265_000                                         # lines: orders placed, changed and withdrawn, and deals
KOBO = {2026: [41650, 9740, 6250, 1265, 505], 2027: [48600, 8950, 7690, 1557, 520]}
LINES = """
    WITH counted AS (
        SELECT range + 1 AS n, (range // $a_day)::INTEGER AS d, range % $a_day AS k,
               (range * 7919 + 13) % 104729 AS a, (range * 611953 + 101) % 1299709 AS b, (range * 15485863 + 7) % 32452843 AS c
        FROM range($before * $a_day, ($before + $days) * $a_day)),
    chosen AS (
        SELECT n, d, $beginning::TIMESTAMP + to_days(d + 2 * (d // 5))
                     + to_milliseconds(36000000 + (k * 15600000) // $a_day) AS moment,
               CASE WHEN a % 100 < 55 THEN 'placed' WHEN a % 100 < 70 THEN 'changed' WHEN a % 100 < 87 THEN 'withdrawn'
                    ELSE 'deal' END AS what,
               CASE WHEN b % 100 < 14 THEN 1 WHEN b % 100 < 35 THEN 2 WHEN b % 100 < 62 THEN 3 WHEN b % 100 < 81 THEN 4
                    ELSE 5 END AS s,
               c % 1000 + 1 AS size, c // 1000 % 401 - 200 AS move, (a // 100 + b // 100) % 1000 AS home
        FROM counted),
    priced AS (
        SELECT *, size * [1, 3, 5, 20, 30][s] * [10, 13, 8, 11, 9][1 + (2 * d + s) % 5] // 10 + 1 AS quantity,
               list_extract($kobo, s) * (9900 + (7 * d + 5 * s) % 9 * 25 + move // 2) // 10000 AS kobo
        FROM chosen)
    SELECT printf('%09d', n) AS line_no, strftime(moment, '%Y-%m-%d %H:%M:%S.%g') AS moment, what,
           ['ALPHACEM', 'BETAOIL', 'CHIBANK', 'DELTAFOODS', 'GREENAGRO'][s] AS symbol,
           CASE n WHEN 104210 THEN '' WHEN 287310 THEN '-854' WHEN 70840014 THEN '4O0' ELSE quantity::VARCHAR END AS quantity,
           CASE n WHEN 419011 THEN '61,15' ELSE printf('%d.%02d', kobo // 100, kobo % 100) END AS price_ngn,
           CASE WHEN home < 846 THEN 'NG' WHEN home < 921 THEN 'GB' WHEN home < 958 THEN 'US' WHEN home < 975 THEN 'ZA'
                WHEN home < 986 THEN 'NA' WHEN home < 994 THEN 'GH' ELSE 'KE' END AS country
    FROM priced ORDER BY n
"""


def trading_days_before(day: date) -> int:
    """Count the days from Monday to Friday between the beginning and this one."""
    weeks, rest = divmod((day - BEGINNING).days, 7)
    if weeks < 0 or rest > 4:
        raise ValueError(f"there is no list for {day}")
    return 5 * weeks + rest


def write(first: date, days: int, place: str) -> int:
    """Write that many trading days into a file. Return the number of lines."""
    values = {"beginning": BEGINNING, "before": trading_days_before(first), "days": days, "a_day": A_DAY,
              "kobo": KOBO[first.year]}
    with duckdb.connect() as database:
        database.execute(f"COPY ({LINES}) TO '{place}' (HEADER)", values)
    return days * A_DAY


if __name__ == "__main__":
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    day, count, file = date.fromisoformat(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
    print(f"{write(day, count, file):,} lines in {file}")
