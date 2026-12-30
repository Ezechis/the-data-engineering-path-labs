#!/usr/bin/env bash
# Let the exchange write its lists, and put them into a new database as they are.
set -euo pipefail
rm -rf lists sent_again lists.duckdb lists.duckdb.wal
printf 'day,name\n2026-12-25,Christmas Day\n2027-01-01,New Year'"'"'s Day\n' > holidays.csv
printf 'day,symbol,close,who,why\n' > decisions.csv
python make_lists.py
duckdb lists.duckdb < load.sql
