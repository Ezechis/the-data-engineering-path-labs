#!/usr/bin/env bash
# Bring the database up to date with the newest list of rates in raw/. Nothing else is touched.
set -eu
count="SELECT count(*) FROM published"
before="$(duckdb -noheader -list work/markets.duckdb -c "$count")"
python src/agree.py agreements/cbn_history.json "$(python src/land.py newest cbn_history)" work/cbn_history.parquet
duckdb work/markets.duckdb < sql/history.sql
echo "rates before: $before, and now: $(duckdb -noheader -list work/markets.duckdb -c "$count")"
