#!/usr/bin/env bash
# Chapter 28 lab: everything the chapter types, with what it prints.
#
# Run from the labs/ch28 folder, with the environment of labs/ch23 switched on:
#     bash commands.sh > my_output.txt 2>&1
#     diff my_output.txt expected_output.txt

set -u
cd "$(dirname "$0")" || exit 1
source ./labkit.sh
rm -rf work
DATABASE=:memory:

plan() {
    # Ask for DuckDB's plan, and keep the lines that say what it opened.
    printf '$ duckdb -c "EXPLAIN ANALYZE %s" | grep -E "Files Read|Row Groups"\n' "$1"
    duckdb -c "EXPLAIN ANALYZE $1" | tr -d '\r' | grep -E "Files Read|Row Groups"
    printf '\n'
}

section "28.1 A report that reads everything"
run 'python3 make_trades.py'
run 'head -n 3 work/trades.csv'

section "28.3 The same rows twice"
run 'python3 two_ways.py'

section "28.4 What stands side by side"
run 'python3 pack.py'
DATABASE=work/shares.duckdb
ask columns.sql "Step 1"
ask columns.sql "Step 2"
ask columns.sql "Step 3"
DATABASE=:memory:

section "28.5 A handful at a time"
run 'python3 handful.py'

section "28.6 What nobody asks for"
ask split.sql "Step 1"
ask split.sql "Step 2"
ask split.sql "Step 3"

section "28.7 A folder for each month"
ask folders.sql "Step 1"
ask folders.sql "Step 2"
ask folders.sql "Step 3"
EVERY="read_parquet('work/by_month/*/*.parquet', hive_partitioning = true)"
plan "SELECT sum(quantity * price) FROM $EVERY WHERE month = '2026-03'"

section "28.8 One order only"
run 'python3 layouts.py'
run 'python3 layouts.py --weighed'

section "28.9 Too many small files"
run 'python3 compact.py arrive'
ask small.sql "Step 1"
plan "SELECT sum(quantity * price) FROM 'work/arriving/*.parquet' WHERE traded_on >= '2026-03-01'"
run 'python3 compact.py'
plan "SELECT sum(quantity * price) AS march FROM 'work/arriving/*.parquet' WHERE traded_on >= '2026-03-01'"

section "28.10 Proving it"
run 'python3 -m pytest -q'

section "Break it on purpose"
run 'python3 break_it.py'
plan "SELECT sum(quantity * price) FROM 'work/arriving/*.parquet' WHERE CAST(traded_on AS VARCHAR) LIKE '2026-03%'"

section "Second reading B. Thirteen bits for five thousand"
run 'python3 bits.py 4127 5000'
