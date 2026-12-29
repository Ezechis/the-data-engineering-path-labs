#!/usr/bin/env bash
# Make the store as it was on the evening of Friday, 15 January 2027, and put the book's files back into models/.
#     bash begin.sh          the beginning of the chapter
#     bash begin.sh 20       the same, and then the evenings up to Wednesday the 20th, with everything made
set -euo pipefail
rm -rf ./*.duckdb target logs snapshots macros good_app_page.sql
cp first/* models/
python evening.py 2027-01-15
# The three tables were there before Chiamaka wrote hers. She tried it out at once, and it was right.
python make.py newest_trades sales_lines sales_page app_page
for day in $(seq 18 "${1:-15}"); do
    python evening.py "2027-01-$day"
    python graph.py make
done
