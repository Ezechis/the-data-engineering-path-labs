#!/usr/bin/env bash
# Make the sales page as Tunde's job left it on the morning of Tuesday, 12 January 2027, and let it be Friday.
set -euo pipefail
rm -f page.duckdb office.duckdb
for day in 05 06 07 08 09 10 11 12; do
    python office.py until "2027-01-$day 06:00" > /dev/null
    python tunde.py
done
echo "... and then Tunde was ill"
python office.py until "2027-01-15 09:00"
