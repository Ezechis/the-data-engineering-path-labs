"""Somebody tidies wanted.toml, and takes out one block too many."""

import re
from pathlib import Path

file = Path("wanted.toml")
text = file.read_text(encoding="utf-8")
file.write_text(re.sub(r"\[depot\.curated\]\n(?:.+\n)+\n", "", text), encoding="utf-8", newline="\n")
print("wanted.toml is", len(text.splitlines()) - len(file.read_text(encoding="utf-8").splitlines()), "lines shorter, and it looks tidier.")
