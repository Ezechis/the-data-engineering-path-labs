"""Make one of the four mistakes in "Break it on purpose", in the file where it belongs.

    python3 break_it.py everything|forever|plain|showkey

commands.sh uses this on a copy of the lab. By hand, make the change in nano instead.
"""

import sys
from pathlib import Path

DOWNLOAD, SETTINGS = Path("fetcher/download.py"), Path("fetcher/settings.py")
MISTAKES = {
    "everything": (DOWNLOAD, "except TryAgain as problem", "except (TryAgain, FetchError) as problem"),
    "forever": (DOWNLOAD, "timeout=settings.timeout", "timeout=None"),
    "plain": (DOWNLOAD, "    partial.write_bytes(body)\n    partial.replace(target)\n", "    target.write_bytes(body)\n"),
    "showkey": (SETTINGS, ", repr=False", ""),
}

file, right, wrong = MISTAKES[sys.argv[1]]
code = file.read_text(encoding="utf-8")
if code.count(right) != 1:
    sys.exit(f"{file} is not as it was in the lab")
file.write_text(code.replace(right, wrong), encoding="utf-8", newline="\n")
