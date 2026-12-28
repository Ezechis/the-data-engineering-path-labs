"""Make one of the four mistakes in "Break it on purpose", in the file where it belongs.

    python3 break_it.py everything|order|novolume|open

commands.sh uses this on a copy of the lab. By hand, make the change in nano instead.
"""

import sys
from pathlib import Path

LIBRARIES = "COPY requirements.txt .\nRUN pip install --no-cache-dir -r requirements.txt\n"
CODE = "COPY src/ src/\n"
MISTAKES = {
    "everything": [("Dockerfile", CODE, "COPY . .\n"), (".dockerignore", ".env\n", "")],
    "order": [("Dockerfile", LIBRARIES + CODE, CODE + LIBRARIES)],
    "novolume": [("compose.yaml", "    volumes:\n      - rates:/var/lib/postgresql/data\n", "")],
    "open": [("compose.yaml", '- "127.0.0.1:', '- "')],
}

for name, right, wrong in MISTAKES[sys.argv[1]]:
    file = Path(name)
    text = file.read_text(encoding="utf-8")
    if text.count(right) != 1:
        sys.exit(f"{file} is not as it was in the lab")
    file.write_text(text.replace(right, wrong), encoding="utf-8", newline="\n")
