"""Stop dead in the middle of writing a file, as a computer does when the power goes.

    python3 stop_halfway.py plain      write to the file itself
    python3 stop_halfway.py careful    write to a .partial file, as fetcher.save does
"""

import os
import sys
from pathlib import Path

body = Path("source/2025-01-15.csv").read_bytes()
target = Path("inbox/2025-01-15.csv")
if sys.argv[1] == "careful":
    target = target.with_name(target.name + ".partial")

target.parent.mkdir(exist_ok=True)
with target.open("wb") as file:
    file.write(body[:138])
    file.flush()
    os._exit(1)  # stop here: nothing below this line, and nothing after it, is ever run
