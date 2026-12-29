#!/usr/bin/env bash
# What we ask the office every evening at five. Run it from the project's folder.
# docs/how-it-comes.md says why it is 120 minutes. On Fridays, ask for everything as well.
set -euo pipefail
python src/take_in.py new --back 120
python src/take_in.py numbers
