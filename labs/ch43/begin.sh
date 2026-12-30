#!/usr/bin/env bash
# Put everything back to Tuesday morning, 30 March 2027. It may be run at any time.
set -euo pipefail
cd "$(dirname "$0")"
rm -rf rights
cp -r first/rights rights
cp first/*.csv .
python make_month.py
echo "Tuesday, 30 March 2027, eight in the morning. $(($(wc -l < in/meter.csv) - 1)) lines in the meter's book, and $(ls rights | wc -l | tr -d ' ') files of rights."
