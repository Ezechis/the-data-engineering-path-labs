"""Has the exchange sent any line twice? Two ways to find out.

    python repeated.py remember orders.csv        remember every number that has gone by
    python repeated.py neighbour orders.csv       remember only the last one
"""

import sys

from belt import rows

way, path = sys.argv[1:]
again = 0
if way == "remember":
    seen = set()
    for line in rows(path):
        again += line["line_no"] in seen
        seen.add(line["line_no"])
else:
    last = ""
    for line in rows(path):
        again += line["line_no"] == last
        last = line["line_no"]
print(f"{again} lines came twice")
