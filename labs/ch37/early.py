"""The same as belt.py, with two stations in another order: first the deals, and only then the checks.

    python early.py orders.csv
"""

import sys

from belt import add_up, checked, rows, show

odd: list[str] = []
deals = (line for line in rows(sys.argv[1]) if line["what"] == "deal")
show(add_up(checked(deals, odd)), odd)
