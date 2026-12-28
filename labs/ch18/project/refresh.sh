#!/usr/bin/env bash
# Bring the database up to date with the list in raw/. Nothing else is touched.
set -eu
count="SELECT count(*) FROM published"
before="$(duckdb -noheader -list work/markets.duckdb -c "$count")"
duckdb work/markets.duckdb < sql/history.sql
echo "rates before: $before, and now: $(duckdb -noheader -list work/markets.duckdb -c "$count")"
