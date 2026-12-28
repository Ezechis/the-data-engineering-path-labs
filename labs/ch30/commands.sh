#!/usr/bin/env bash
# Chapter 30 lab: everything the chapter types, with what it prints.
#
# Run from the labs/ch30 folder, with the environment of labs/ch23 switched on:
#     bash commands.sh > my_output.txt 2>&1
#     diff my_output.txt expected_output.txt

set -u
cd "$(dirname "$0")" || exit 1
source ./labkit.sh
DATABASE=year.duckdb

section "30.1 Three right answers"
begin_again
for number in 1 2 3; do ask three.sql "Step $number"; done

section "30.3 Four words to ask about"
for number in 1 2 3; do ask words.sql "Step $number"; done

section "30.5 What is one row?"
for number in 1 2 3 4; do ask grain.sql "Step $number"; done

section "30.9 Build it, and count the rows"
run 'duckdb year.duckdb < first_try.sql'
run 'python one_row.py trade_report trade_id'
ask look.sql "Step 1"
ask look.sql "Step 2"
run 'duckdb year.duckdb < trade_report.sql'
run 'python one_row.py trade_report trade_id'
ask look.sql "Step 3"
ask look.sql "Step 4"

section "30.10 The answer, in one sentence"
for number in 5 6 7; do ask look.sql "Step $number"; done

section "30.11 Proving it"
run 'python -m pytest -q'

section "Lab 30, worked answers"
answer 1 2 3
run 'python one_row.py client_months "client_no, month"'
run 'python one_row.py client_months client_no'

section "Your own piece"
run 'python yours.py sample/first_try.md'
run 'python yours.py sample/best_clients.md'

section "Break it on purpose"
broken 1
run 'python one_row.py short_report trade_id'
broken 2 3 4

section "Second reading A. The crow's foot"
for number in 1 2; do ask crow.sql "Step $number"; done

section "Second reading B. When the row that you want is not there"
ask bill.sql "Step 1"
