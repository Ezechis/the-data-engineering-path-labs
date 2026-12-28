#!/usr/bin/env bash
# Chapter 22 lab: everything the chapter types, with what it prints.
#
# Run from the labs/ch22 folder, with its environment switched on:
#     bash commands.sh > my_output.txt 2>&1
#     diff my_output.txt expected_output.txt

set -u
cd "$(dirname "$0")" || exit 1
source ./labkit.sh
begin_again

section "22.1 A file from somebody who has left"
run "duckdb brokerage.duckdb < inherited/final_report_v3_USE_THIS.sql"

section "22.3 Lay it out"
run "python side_by_side.py inherited/final_report_v3_USE_THIS.sql laid_out.sql"

section "22.4 Names, and a first line"
run "duckdb brokerage.duckdb < clients_in_january.sql"

section "22.5 Four checks"
run "python faults.py"

section "22.6 Read it, clause by clause"
run "duckdb brokerage.duckdb < lost_and_doubled.sql"

section "22.7 Kind rows, and nasty rows"
run "python review.py eight kind.sql"
run "python review.py eight nasty.sql"

section "22.8 Proving it"
run "python review.py answers/eight nasty.sql"
run "python -m pytest -q"

section "Part B"
run "python answers/which_checks.py"
run "duckdb brokerage.duckdb < to_review.sql"
run "duckdb brokerage.duckdb < answers/january_clients.sql"

section "Break it on purpose"
typed break.sql "Step 1"
typed break.sql "Step 2"

section "Your own piece"
run 'python yours.py sample/nasty_rows.sql'

section "Second reading A. Test the test"
run "python spoil.py"
run "python spoil.py answers/midnight.sql"

section "Second reading B. Change a question that people use"
run "python side_by_side.py eight/3_rate_of_each_trade.sql answers/eight/3_rate_of_each_trade.sql"
run "python side_by_side.py eight/5_orders_in_january.sql answers/eight/5_orders_in_january.sql"
