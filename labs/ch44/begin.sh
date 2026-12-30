#!/usr/bin/env bash
# Put everything back to Thursday morning, 15 April 2027. It may be run at any time.
set -euo pipefail
cd "$(dirname "$0")"
rm -rf in folder printed files firm.ducklake firm.ducklake.wal
python make_office.py
echo "Thursday, 15 April 2027. $(ls in/trades | wc -l | tr -d ' ') evenings have come in, and there are $(ls folder | wc -l | tr -d ' ') files in the folder."
