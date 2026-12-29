#!/usr/bin/env bash
# Chapter 34 lab: everything the chapter types, with what it prints.
#
# Run from the labs/ch34 folder, with the environment of labs/ch23 switched on:
#     bash commands.sh > my_output.txt 2>&1
#     diff my_output.txt expected_output.txt

set -u
cd "$(dirname "$0")" || exit 1
source ./labkit.sh
rm -rf raw every_evening first_week good_week
DATABASE=office.duckdb

office() { run "python office.py until \"2027-01-$1\""; }
mark() { for number in "$@"; do ask marks.sql "Step $number"; done; }

section "34.1 An office that plays a week"
office "04 17:00"
run 'duckdb office.duckdb -c "SELECT trade_id, trade_date, quantity, changed_at FROM trades ORDER BY trade_id DESC LIMIT 3"'

section "34.3 Everything, every evening"
run 'python take_in.py everything'
office "05 17:00"
run 'python take_in.py everything'
run 'python play.py'
run 'python compare.py'

section "34.4 Only what is new"
run 'mv raw every_evening'
office "04 17:00"
run 'python take_in.py everything'
office "05 17:00"
run 'python take_in.py new'
run 'cat raw/office_trades/2027-01-05/1/after_*.csv'
run 'bash evenings.sh 6 8 new'

section "34.5 Friday"
run 'python play.py'
run 'python compare.py'

section "34.6 The form that had been open"
office "06 17:00"
mark 1 2
office "07 17:00"
mark 3

section "34.7 Look back a little"
run 'mv raw first_week'
office "04 17:00"
run 'python take_in.py everything'
run 'bash evenings.sh 5 8 "new --back 120"'
run 'python play.py'
run 'python compare.py'

section "34.8 What no stamp can tell you"
run 'python take_in.py numbers'
run 'python play.py'
run 'python compare.py'
run 'grep T-1324 raw/office_trades/*/*/*.csv'
run "duckdb office.duckdb -csv -noheader -c \"FROM trades WHERE trade_id = 'T-1324'\""
run 'python take_in.py everything'
run 'python play.py'
run 'python compare.py'

section "34.9 Keep every answer"
run "duckdb -c \"SELECT source, day, copy, bytes, parse_filename(file) AS answer FROM 'raw/arrived.csv'\""
run 'grep T-1303 raw/office_trades/*/*/*.csv'

section "34.10 Proving it"
run 'mv trades.duckdb friday.duckdb'
run 'rm office.duckdb'
run 'python play.py'
run 'python compare.py trades.duckdb friday.duckdb'
run 'python -m pytest -q'

section "Lab 34, worked answers"
printf '$ duckdb < answers.sql\n'
duckdb < answers.sql 2>&1 | tr -d '\r'
printf '\n'

section "Your own piece"
run 'python yours.py sample/first_try.sql'
run 'python yours.py sample/new_visits.sql'

section "Break it on purpose"
note "1. Half a list"
run 'head -n 100 raw/office_numbers/2027-01-08/1/numbers.csv > numbers.csv'
run 'python land.py keep office_numbers 2027-01-08 numbers.csv'
run 'python play.py'
run 'duckdb trades.duckdb -c "SELECT count(*) AS trades FROM trades"'
run 'echo "raw/office_numbers/2027-01-08/2/numbers.csv  half a list, the line broke" >> set_aside.txt'
run 'python play.py'
note "2. Somebody counts, although nobody looked back"
run 'mv raw good_week'
run 'cp -r first_week raw'
office "08 17:00"
run 'python take_in.py numbers'
run 'python play.py'
note "3. Somebody tidies up"
run 'rm -f raw/office_trades/2027-01-06/1/after_*.csv'
run 'python play.py'
run 'python land.py check'

section "Second reading A. A file in the folder"
run 'ls inbox'
run 'python collect.py'
run 'cp later/* inbox/'
run 'python collect.py'
run 'python collect.py'

section "Second reading B. An answer in pages"
office "07 14:31"
mark 4
office "07 14:32"
mark 5 6
