#!/usr/bin/env bash
# Play the six weeks, and put them into a new database.
set -euo pipefail
rm -rf month month.duckdb month.duckdb.wal last_look.txt
python make_month.py
duckdb month.duckdb < load.sql
