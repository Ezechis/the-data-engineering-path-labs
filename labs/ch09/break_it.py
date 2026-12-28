"""Make one of the chapter's three mistakes in ratesparser/parse.py.

    python3 break_it.py floats
    python3 break_it.py encoding
    python3 break_it.py quiet

commands.sh uses this on a copy. In the lab you make the changes by hand.
To undo one:  git restore ratesparser/parse.py
"""

import sys
from pathlib import Path

PARSE = Path("ratesparser/parse.py")
ROW = """            rows.append(read_row(fields, f"{path.name} line {reader.line_num}"))
"""
QUIET = """            try:
                rows.append(read_row(fields, f"{path.name} line {reader.line_num}"))
            except RatesError:
                pass
"""
MISTAKES = {
    "floats": ("Decimal(text.strip())", "Decimal(float(text.strip()))"),
    "encoding": ('encoding="utf-8-sig"', 'encoding="utf-8"'),
    "quiet": (ROW, QUIET),
}

right, wrong = MISTAKES[sys.argv[1]]
code = PARSE.read_text(encoding="utf-8")
if code.count(right) != 1:
    sys.exit("parse.py is not as the lab left it. Type: git restore ratesparser/parse.py")
PARSE.write_text(code.replace(right, wrong), encoding="utf-8", newline="\n")
