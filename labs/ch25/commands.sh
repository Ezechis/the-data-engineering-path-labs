#!/usr/bin/env bash
# Chapter 25 lab: everything the chapter types, with what it prints.
#
# Run from the labs/ch25 folder, with the environment of labs/ch23 switched on:
#     bash commands.sh > my_output.txt 2>&1
#     diff my_output.txt expected_output.txt

set -u
cd "$(dirname "$0")" || exit 1
source ./labkit.sh
DATABASE=lab25.duckdb
rm -rf raw work aside big

section "25.1 The only copy"
run 'python spreadsheet.py data/accounts_2026-03-02.csv work/saved_again.csv'
run 'head -n 4 data/accounts_2026-03-02.csv'
run 'head -n 4 work/saved_again.csv'
step 1

section "25.3 Keep what came"
run 'python land.py keep accounts 2026-03-02 data/accounts_2026-03-02.csv --arrived 2026-03-02'
run 'python land.py keep accounts 2026-03-02 data/accounts_2026-03-02.csv'
run 'for day in 02 03 04; do python land.py keep prices 2026-03-$day data/prices/2026-03-$day.csv --arrived 2026-03-$day; done'
run 'cut -d , -f 1-5 raw/arrived.csv'
run 'python land.py check'

section "25.5 An agreement in writing"
run 'python commas.py'
step 2
run 'python agree.py agreements/accounts.json "$(python land.py newest accounts)" work/accounts.parquet'
step 3
run 'python agree.py agreements/accounts.json work/saved_again.csv; echo $?'

section "25.6 Rules for a document"
run 'python documents.py agreements/company.schema.json data/companies.json'
run 'head -n 9 aside/CHIBANK.json'

section "25.7 The same rows, column by column"
run 'mkdir -p big; duckdb < make_prices.sql'
step 4 5 6
run "duckdb -c \"EXPLAIN ANALYZE SELECT avg(close) FROM 'big/prices.parquet' WHERE day = '2025-05-01'\" | grep -o 'Row Groups Scanned: [0-9] / [0-9]'"

section "25.8 The publisher changes something"
run 'head -n 3 data/prices/2026-03-02.csv data/prices/2026-03-03.csv data/prices/2026-03-04.csv'
step 7 8 9

section "25.9 Let it in, or say why not"
run 'for day in 02 03 04 05; do python agree.py agreements/prices.json data/prices/2026-03-$day.csv; done'
run 'python land.py keep prices 2026-03-04 data/prices_again/2026-03-04.csv --arrived 2026-03-05'
run 'for file in $(python land.py newest prices --each-day); do python agree.py agreements/prices_2.json $file work/prices/$(basename $file .csv).parquet; done'
step 10
run 'python agree.py agreements/prices_2.json data/prices/2026-03-06.csv; head -n 2 data/prices/2026-03-06.csv'

section "25.10 Proving it"
step 11
run 'python -m pytest -q'

section "Lab 25, Part B"
answer 1
run 'python agree.py agreements/accounts_2.json data/accounts_2026-03-02.csv; python agree.py agreements/accounts_2.json data/accounts_2026-03-09.csv'
answer 3

section "Break it on purpose"
run 'chmod u+w raw/accounts/2026-03-02/1/accounts_2026-03-02.csv'
run "sed -i 's/125000.50/125000.05/' raw/accounts/2026-03-02/1/accounts_2026-03-02.csv"
run 'python land.py check'
run 'head -n 100001 big/prices.csv > work/cut.csv; head -c 700000 big/prices.parquet > work/cut.parquet'
broken 1 2
run "python -c \"from jsonschema import Draft202012Validator as V; print(V({'format': 'date'}).is_valid('31/02/2009'), V({'format': 'date'}, format_checker=V.FORMAT_CHECKER).is_valid('31/02/2009'))\""
run 'python agree.py agreements/anything.json work/saved_again.csv'

section "Your own piece"
run 'python yours.py sample/bureau.json'

section "Second reading A. An agreement that travels with the data"
run 'python avro_prices.py'

section "Second reading B. One big file, and four workers"
run 'tail -c 1000000 big/prices.csv | tail -n 1'
run 'tail -c 1000000 big/prices.csv.gz | gzip -dc | tail -n 1'
