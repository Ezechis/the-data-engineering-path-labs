#!/usr/bin/env bash
# Chapter 33 lab: everything the chapter types, with what it prints.
#
# Run from the labs/ch33 folder, with the environment of labs/ch23 switched on:
#     bash commands.sh > my_output.txt 2>&1
#     diff my_output.txt expected_output.txt

set -u
cd "$(dirname "$0")" || exit 1
source ./labkit.sh
DATABASE=year.duckdb
rm -f vault.duckdb

school() { for number in "$@"; do ask schools.sql "Step $number"; done; }

section "33.3 The wall"
begin_again
run 'python history.py | tail -n 1'
run 'python materialize.py | tail -n 1'

section "33.5 The puncture kit"
run 'python materialize.py wide/wide_trades.sql | tail -n 1'
run 'duckdb year.duckdb -line -c "SELECT * FROM wide_trades WHERE trade_id = '"'T-1062'"'"'

section "33.6 The goods book"
run 'python materialize.py wide/wide_trades.sql vault/*.sql | tail -n 10'
school 1 2

section "33.7 Four questions to four models"
run 'python compare.py'

section "33.8 What a change costs"
run 'python change.py'

section "33.9 Two firms, one client"
school 3 4 5 6

section "33.12 Proving it"
run 'python -m pytest -q'

section "Your own piece"
run 'python yours.py sample/first_try.sql'
run 'python yours.py sample/for_the_branches.sql'

section "Break it on purpose"
broken 1 2
run 'python materialize.py | tail -n 1'
broken 2 3 4

section "Second reading A. How a vault is loaded"
run 'python vault.py'
run 'python vault.py'
DATABASE=vault.duckdb
ask vault.sql "Step 1"
