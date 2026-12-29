#!/usr/bin/env bash
# Make the exchange's list of two days, and a sample of its first thousand lines.
set -euo pipefail
rm -f orders.csv sample.csv deals.csv deals.csv.part saved.csv market.duckdb
python exchange.py 2026-01-12 2 orders.csv
head -n 1001 orders.csv > sample.csv
echo "$(wc -c < orders.csv) bytes in orders.csv, and $(($(wc -l < sample.csv) - 1)) lines in sample.csv"
