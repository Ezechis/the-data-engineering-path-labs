"""List every row of a file that cannot be trusted, with the reason.

    python3 list_problems.py FILE
"""

import csv
import sys

from ratesparser import RatesError, read_row

problems = []
with open(sys.argv[1], encoding="utf-8-sig", newline="") as file:
    reader = csv.reader(file)
    next(reader)  # the headings
    rows = 0
    for fields in reader:
        rows = rows + 1
        try:
            read_row(fields, f"line {reader.line_num}")
        except RatesError as error:
            problems.append(error)

for problem in problems:
    print(problem)
print(f"{len(problems)} of {rows} rows cannot be trusted")
if problems:
    sys.exit(1)
